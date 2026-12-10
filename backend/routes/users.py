"""
User Routes Module (Extended for RBAC, Signed Bearer Tokens, Logout & Audit Logging).
Preserves backward compatibility for existing patient registration and login contracts.
"""

from typing import Optional
from fastapi import APIRouter, Header, HTTPException, status
from backend.database import execute_query, execute_update
from backend.models import UserLogin, UserRegister, UserResponse
from backend.services.audit_service import log_audit_event
from backend.services.auth import hash_password, verify_password
from backend.services.rbac_service import create_access_token, decode_access_token, revoke_token

router = APIRouter()


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register_user(user: UserRegister):
    """
    Register a new patient account. Public registration always assigns role='patient'
    and never accepts privileged role escalation.
    """
    normalized_email = user.email.strip().lower()
    clean_name = user.name.strip()

    check_query = "SELECT user_id FROM users WHERE LOWER(email) = %s"
    existing_user = execute_query(check_query, (normalized_email,))

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered. Please use a different email.",
        )

    hashed_password = hash_password(user.password)

    insert_query = """
    INSERT INTO users (name, email, password_hash, role, is_active, created_at)
    VALUES (%s, %s, %s, 'patient', 1, NOW())
    """
    rows_affected = execute_update(insert_query, (clean_name, normalized_email, hashed_password))

    if rows_affected > 0:
        new_row = execute_query("SELECT user_id FROM users WHERE LOWER(email) = %s", (normalized_email,))
        uid = new_row[0]["user_id"] if new_row else None
        log_audit_event(uid, "patient", "user_register", "users", uid, "success")
        return {"message": "User registered successfully"}
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Registration failed. Please try again.",
    )


@router.post("/login")
async def login_user(user: UserLogin):
    """Authenticate a user and issue a signed Bearer session token with role metadata."""
    normalized_email = user.email.strip().lower()

    query = "SELECT user_id, name, email, password_hash, role, is_active FROM users WHERE LOWER(email) = %s"
    user_result = execute_query(query, (normalized_email,))

    if not user_result:
        log_audit_event(None, "anonymous", "user_login", "users", None, "failed_not_found")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No account found with this email address.",
        )

    db_user = user_result[0]

    if not bool(db_user.get("is_active", 1)):
        log_audit_event(db_user["user_id"], db_user.get("role", "patient"), "user_login", "users", db_user["user_id"], "denied_inactive")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account has been deactivated. Contact an administrator.",
        )

    if not verify_password(user.password, db_user["password_hash"]):
        log_audit_event(db_user["user_id"], db_user.get("role", "patient"), "user_login", "users", db_user["user_id"], "failed_password")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password. Please try again.",
        )

    role = db_user.get("role") or "patient"
    token = create_access_token(db_user["user_id"], role)
    log_audit_event(db_user["user_id"], role, "user_login", "users", db_user["user_id"], "success")

    return {
        "user_id": db_user["user_id"],
        "name": db_user["name"],
        "email": db_user["email"],
        "role": role,
        "is_active": True,
        "access_token": token,
        "token_type": "bearer",
    }


@router.post("/logout")
async def logout_user(authorization: Optional[str] = Header(None)):
    """Invalidate the caller's Bearer session token on logout."""
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1].strip()
        payload = decode_access_token(token)
        revoke_token(token)
        if payload:
            log_audit_event(payload.get("sub"), payload.get("role", "patient"), "user_logout", "users", payload.get("sub"), "success")
    return {"message": "Logged out successfully"}


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, authorization: Optional[str] = Header(None)):
    """Fetch user profile by ID (enforces ownership/admin check when Bearer token is present)."""
    if authorization and authorization.lower().startswith("bearer "):
        payload = decode_access_token(authorization.split(" ", 1)[1].strip())
        if not payload:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token.")
        if int(payload["sub"]) != user_id and payload.get("role") != "admin":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied to another user's profile.")

    query = "SELECT user_id, name, email, created_at FROM users WHERE user_id = %s"
    result = execute_query(query, (user_id,))
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user = result[0]
    if user.get("created_at"):
        user["created_at"] = user["created_at"].strftime("%Y-%m-%d %H:%M:%S")
    return user
