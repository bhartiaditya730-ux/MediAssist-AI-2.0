"""
Centralized Audit Logging Service.
Records security, RBAC, consent, consultation, and administrative governance events
without storing passwords, hashes, tokens, or unnecessary sensitive medical details.
"""

import json
import logging
from typing import Any, Dict, Optional
from backend.database import execute_update

logger = logging.getLogger(__name__)

_FORBIDDEN_META_KEYS = {"password", "password_hash", "token", "access_token", "secret"}


def _sanitize_metadata(meta: Optional[Dict[str, Any]]) -> str:
    if not meta:
        return "{}"
    clean = {}
    for k, v in meta.items():
        if str(k).lower() in _FORBIDDEN_META_KEYS:
            continue
        clean[str(k)] = str(v)[:200] if v is not None else None
    return json.dumps(clean)


def log_audit_event(
    actor_user_id: Optional[int],
    actor_role: str,
    action: str,
    resource_type: str,
    resource_id: Optional[Any] = None,
    outcome: str = "success",
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    """Append an immutable audit log entry to MySQL audit_logs."""
    try:
        execute_update(
            """
            INSERT INTO audit_logs (
                actor_user_id, actor_role, action, resource_type, resource_id, outcome, metadata
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                actor_user_id,
                (actor_role or "anonymous")[:32],
                action[:100],
                resource_type[:64],
                str(resource_id)[:64] if resource_id is not None else None,
                outcome[:32],
                _sanitize_metadata(metadata),
            ),
        )
    except Exception as exc:
        logger.warning(f"Audit log write skipped: {exc}")
