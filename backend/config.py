"""
Centralized Runtime Configuration & Production Safety Validation for MediAssist AI.
Separates development and production modes, configures structured logging without
leaking secrets or patient-identifiable data, and validates mandatory production settings.
"""

import logging
import os
from typing import List
from dotenv import load_dotenv

load_dotenv()

_PLACEHOLDER_PREFIXES = ("YOUR_", "PASTE_", "CHANGE_ME", "REPLACE_")


def get_app_env() -> str:
    return (os.getenv("APP_ENV") or "development").strip().lower()


def is_production() -> bool:
    return get_app_env() == "production"


def is_debug_enabled() -> bool:
    val = (os.getenv("DEBUG") or "false").strip().lower()
    if is_production():
        return False
    return val in ("1", "true", "yes")


def is_api_docs_enabled() -> bool:
    raw = os.getenv("ENABLE_API_DOCS")
    if raw is not None:
        return raw.strip().lower() in ("1", "true", "yes")
    return not is_production()


def get_cors_origins() -> List[str]:
    raw = (os.getenv("CORS_ALLOW_ORIGINS") or "").strip()
    if raw:
        return [o.strip() for o in raw.split(",") if o.strip()]
    return [
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]


def _is_placeholder(val: str) -> bool:
    upper = val.strip().upper()
    return (not upper) or any(upper.startswith(p) for p in _PLACEHOLDER_PREFIXES)


def validate_production_config() -> None:
    """Fail fast in production when mandatory security or DB settings are missing/placeholders."""
    if not is_production():
        return

    errors: List[str] = []
    if (os.getenv("DEBUG") or "false").strip().lower() in ("1", "true", "yes"):
        errors.append("DEBUG must be false in production.")

    auth_secret = (os.getenv("AUTH_SECRET_KEY") or "").strip()
    if _is_placeholder(auth_secret) or len(auth_secret) < 24:
        errors.append("AUTH_SECRET_KEY must be set to a strong non-placeholder secret (>=24 chars) in production.")

    for var in ("MYSQL_HOST", "MYSQL_DATABASE", "MYSQL_USER", "MYSQL_PASSWORD"):
        val = (os.getenv(var) or "").strip()
        if _is_placeholder(val):
            errors.append(f"{var} must be configured with a non-placeholder value in production.")

    if errors:
        raise RuntimeError("Invalid production configuration: " + "; ".join(errors))


def setup_logging() -> logging.Logger:
    """Configure structured, secret-safe application logging."""
    level_name = (os.getenv("LOG_LEVEL") or "INFO").strip().upper()
    level = getattr(logging, level_name, logging.INFO)
    root = logging.getLogger()
    if not root.handlers:
        logging.basicConfig(
            level=level,
            format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S",
        )
    else:
        root.setLevel(level)
    return logging.getLogger("mediassist")
