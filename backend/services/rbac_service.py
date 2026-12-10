"""
Centralized Role-Based Access Control (RBAC) & Signed Session Token Service.
Issues HMAC-SHA256 signed Bearer tokens, supports server-side token revocation,
and enforces role, doctor-approval, and patient-consent checks on the backend.
"""

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from typing import Any, Callable, Dict, Optional, Tuple
from fastapi import Depends, Header, HTTPException, status

from backend.config import is_production
from backend.database import execute_query, execute_update
from backend.services.audit_service import log_audit_event

_EPHEMERAL_SECRET = secrets.token_hex(32)
TOKEN_TTL_SECONDS = int(os.getenv("AUTH_TOKEN_TTL_SECONDS", "28800"))  # 8 hours


def _get_signing_key() -> bytes:
    secret = (os.getenv("AUTH_SECRET_KEY") or "").strip()
    if is_production() and (not secret or secret.startswith(("PASTE_", "YOUR_"))):
        raise RuntimeError("AUTH_SECRET_KEY must be configured in production.")
    return (secret or _EPHEMERAL_SECRET).encode("utf-8")


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(s: str) -> bytes:
    pad = "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + pad)


def create_access_token(user_id: int, role: str) -> str:
    """Create an HMAC-SHA256 signed session token containing user_id, role, jti, and exp."""
    now = int(time.time())
    payload = {
        "sub": int(user_id),
        "role": role,
        "jti": secrets.token_hex(12),
        "iat": now,
        "exp": now + TOKEN_TTL_SECONDS,
    }
    payload_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    sig = hmac.new(_get_signing_key(), payload_b64.encode("ascii"), hashlib.sha256).digest()
    return f"{payload_b64}.{_b64url_encode(sig)}"


def _is_token_revoked(jti: str) -> bool:
    if not jti:
        return True
    rows = execute_query("SELECT 1 FROM revoked_tokens WHERE jti = %s LIMIT 1", (jti,))
    return bool(rows)


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify signature, expiration, and persistent MySQL revocation status of a signed token."""
    try:
        parts = token.split(".")
        if len(parts) != 2:
            return None
        payload_b64, sig_b64 = parts
        expected_sig = hmac.new(_get_signing_key(), payload_b64.encode("ascii"), hashlib.sha256).digest()
        actual_sig = _b64url_decode(sig_b64)
        if not hmac.compare_digest(expected_sig, actual_sig):
            return None
        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
        if int(payload.get("exp", 0)) < int(time.time()):
            return None
        jti = payload.get("jti")
        if _is_token_revoked(jti):
            return None
        return payload
    except Exception:
        return None


def revoke_token(token: str) -> bool:
    """Persistently revoke a signed token in MySQL and purge expired revocation rows."""
    payload = decode_access_token(token)
    if not payload or not payload.get("jti"):
        return False
    now = int(time.time())
    execute_update("DELETE FROM revoked_tokens WHERE expires_at < %s", (now,))
    execute_update(
        "INSERT IGNORE INTO revoked_tokens (jti, expires_at) VALUES (%s, %s)",
        (payload["jti"], int(payload.get("exp", now))),
    )
    return True


def _extract_bearer(authorization: Optional[str]) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Missing Bearer token.",
        )
    return authorization.split(" ", 1)[1].strip()


def get_current_user(authorization: Optional[str] = Header(None)) -> Dict[str, Any]:
    """FastAPI dependency: verify Bearer token and live MySQL user/role/is_active status."""
    token = _extract_bearer(authorization)
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid, expired, or logged-out session token.",
        )
    uid = int(payload["sub"])
    rows = execute_query(
        "SELECT user_id, name, email, role, is_active FROM users WHERE user_id = %s",
        (uid,),
    )
    if not rows:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User account no longer exists.")
    user = rows[0]
    if not bool(user.get("is_active", 1)):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account is deactivated.")
    user["role"] = user.get("role") or "patient"
    user["is_active"] = bool(user.get("is_active", 1))
    return user


def require_roles(*allowed_roles: str) -> Callable[[Dict[str, Any]], Dict[str, Any]]:
    """FastAPI dependency factory enforcing strict backend role authorization."""
    def _checker(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
        if current_user["role"] not in allowed_roles:
            log_audit_event(
                actor_user_id=current_user["user_id"],
                actor_role=current_user["role"],
                action="unauthorized_role_access",
                resource_type="api_endpoint",
                outcome="denied",
                metadata={"required_roles": ",".join(allowed_roles)},
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required role: {', '.join(allowed_roles)}.",
            )
        return current_user
    return _checker


def require_approved_doctor(current_user: Dict[str, Any] = Depends(require_roles("doctor"))) -> Dict[str, Any]:
    """Ensure the authenticated doctor has an approved doctor_profiles record."""
    rows = execute_query(
        "SELECT * FROM doctor_profiles WHERE user_id = %s",
        (current_user["user_id"],),
    )
    if not rows:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Doctor profile not found.")
    doc = rows[0]
    if doc["verification_status"] != "approved":
        log_audit_event(
            actor_user_id=current_user["user_id"],
            actor_role="doctor",
            action="unapproved_doctor_access_attempt",
            resource_type="doctor_portal",
            resource_id=doc["doctor_id"],
            outcome="denied",
            metadata={"verification_status": doc["verification_status"]},
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Doctor account is '{doc['verification_status']}'. Admin approval is required.",
        )
    current_user["doctor_profile"] = doc
    return current_user


def verify_doctor_patient_consent(doctor_id: int, patient_id: int) -> bool:
    """Verify both active assignment and valid approved patient consent exist."""
    rows = execute_query(
        """
        SELECT assignment_id
        FROM doctor_patient_assignments
        WHERE doctor_id = %s
          AND patient_id = %s
          AND assignment_status = 'approved'
          AND consent_status = 'approved'
        LIMIT 1
        """,
        (doctor_id, patient_id),
    )
    return bool(rows)


def authorize_patient_clinical_access(
    current_user: Dict[str, Any],
    target_patient_id: int,
    resource_type: str,
) -> None:
    """
    Enforce strict authorization on patient clinical records and prediction history:
    - patient: own user_id only
    - doctor: approved doctor with active assignment and valid patient consent
    - admin: denied by default (no unrestricted clinical record access)
    """
    role = current_user["role"]
    actor_id = current_user["user_id"]

    if role == "patient":
        if actor_id != target_patient_id:
            log_audit_event(actor_id, role, "cross_patient_access_denied", resource_type, target_patient_id, "denied")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: you can only access your own records.",
            )
        return

    if role == "doctor":
        doc_rows = execute_query(
            "SELECT doctor_id, verification_status FROM doctor_profiles WHERE user_id = %s",
            (actor_id,),
        )
        if not doc_rows or doc_rows[0]["verification_status"] != "approved":
            log_audit_event(actor_id, role, "unapproved_doctor_clinical_access", resource_type, target_patient_id, "denied")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: approved doctor status required.",
            )
        if not verify_doctor_patient_consent(int(doc_rows[0]["doctor_id"]), target_patient_id):
            log_audit_event(actor_id, role, "no_consent_clinical_access", resource_type, target_patient_id, "denied")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: active assignment and valid patient consent required.",
            )
        log_audit_event(actor_id, role, "consented_clinical_access", resource_type, target_patient_id, "success")
        return

    log_audit_event(actor_id, role, "admin_clinical_access_denied", resource_type, target_patient_id, "denied")
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Access denied: administrators do not have default clinical record access.",
    )
