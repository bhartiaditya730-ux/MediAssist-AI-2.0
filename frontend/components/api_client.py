"""
Centralized FastAPI Backend Client for the Streamlit Frontend.
Preserves existing API contracts and endpoints.
"""

import os
import re
from typing import Any, Dict, Optional, Tuple
import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")


def normalize_email(email: str) -> str:
    """Normalize email consistently across registration and login."""
    return (email or "").strip().lower()


def is_valid_email(email: str) -> bool:
    """Validate normalized email format."""
    return bool(EMAIL_REGEX.match(normalize_email(email)))


def _extract_error_detail(data: Any, fallback: str = "Request failed") -> str:
    """Convert FastAPI string or Pydantic list error details into a clean message."""
    if isinstance(data, dict):
        detail = data.get("detail", fallback)
    else:
        detail = data or fallback
    if isinstance(detail, list):
        msgs = []
        for item in detail:
            if isinstance(item, dict):
                loc = ".".join(str(x) for x in item.get("loc", []) if x != "body")
                msg = item.get("msg", "Invalid value")
                msgs.append(f"{loc}: {msg}" if loc else msg)
            else:
                msgs.append(str(item))
        return "; ".join(msgs) if msgs else fallback
    return str(detail)


def _auth_headers() -> Dict[str, str]:
    """Attach Bearer token from Streamlit session_state when authenticated."""
    try:
        import streamlit as st
        tok = st.session_state.get("auth_token")
        if tok:
            return {"Authorization": f"Bearer {tok}"}
    except Exception:
        pass
    return {}


def _handle_unauthorized(status_code: int) -> None:
    """Clear stale Streamlit session credentials when backend returns 401."""
    if status_code != 401:
        return
    try:
        import streamlit as st
        if st.session_state.get("auth_token"):
            for k in ("auth_token", "user_id", "user_name", "user_email", "user_role"):
                st.session_state.pop(k, None)
            st.session_state["session_expired"] = True
    except Exception:
        pass


def api_get(
    path: str,
    params: Optional[Dict[str, Any]] = None,
    timeout: int = 10,
) -> Tuple[bool, Any, Optional[str]]:
    """Perform a GET request against the FastAPI backend."""
    try:
        resp = requests.get(f"{BACKEND_URL}{path}", params=params, headers=_auth_headers(), timeout=timeout)
        if resp.status_code == 200:
            return True, resp.json(), None
        _handle_unauthorized(resp.status_code)
        try:
            detail = _extract_error_detail(resp.json(), resp.text)
        except Exception:
            detail = resp.text
        return False, None, f"Error {resp.status_code}: {detail}"
    except requests.exceptions.ConnectionError:
        return False, None, "Cannot connect to backend server. Ensure FastAPI is running on port 8000."
    except requests.exceptions.Timeout:
        return False, None, "Backend request timed out. Please try again."
    except Exception as exc:
        return False, None, f"Unexpected error: {exc}"


def api_post(
    path: str,
    payload: Optional[Dict[str, Any]] = None,
    timeout: int = 10,
) -> Tuple[bool, int, Any, Optional[str]]:
    """Perform a POST request against the FastAPI backend."""
    return _api_body_req("POST", path, payload, timeout=timeout)


def api_put(path: str, payload: Dict[str, Any], timeout: int = 10) -> Tuple[bool, int, Any, Optional[str]]:
    return _api_body_req("PUT", path, payload, timeout=timeout)


def api_patch(path: str, payload: Dict[str, Any], timeout: int = 10) -> Tuple[bool, int, Any, Optional[str]]:
    return _api_body_req("PATCH", path, payload, timeout=timeout)


def api_delete(path: str, params: Optional[Dict[str, Any]] = None, timeout: int = 10) -> Tuple[bool, int, Any, Optional[str]]:
    try:
        resp = requests.delete(f"{BACKEND_URL}{path}", params=params, headers=_auth_headers(), timeout=timeout)
        try:
            data = resp.json()
        except Exception:
            data = {"detail": resp.text}
        if resp.status_code in (200, 204):
            return True, resp.status_code, data, None
        _handle_unauthorized(resp.status_code)
        return False, resp.status_code, data, _extract_error_detail(data, "Request failed")
    except Exception as exc:
        return False, 0, None, f"Unexpected error: {exc}"


def _api_body_req(
    method: str,
    path: str,
    payload: Optional[Dict[str, Any]],
    timeout: int = 10,
) -> Tuple[bool, int, Any, Optional[str]]:
    try:
        resp = requests.request(method, f"{BACKEND_URL}{path}", json=payload, headers=_auth_headers(), timeout=timeout)
        try:
            data = resp.json()
        except Exception:
            data = {"detail": resp.text}
        if resp.status_code in (200, 201):
            return True, resp.status_code, data, None
        _handle_unauthorized(resp.status_code)
        return False, resp.status_code, data, _extract_error_detail(data, "Request failed")
    except requests.exceptions.ConnectionError:
        return False, 0, None, "Cannot connect to backend server. Ensure FastAPI is running on port 8000."
    except requests.exceptions.Timeout:
        return False, 0, None, "Backend request timed out. Please try again."
    except Exception as exc:
        return False, 0, None, f"Unexpected error: {exc}"


@st.cache_data(ttl=30, show_spinner=False)
def _fetch_models_status_cached() -> Tuple[bool, Dict[str, Any]]:
    """Cache public non-PII model registry status across Streamlit reruns."""
    ok, data, _ = api_get("/api/prediction/models", timeout=4)
    if ok and isinstance(data, dict):
        return True, data
    return False, {}


def get_models_status() -> Tuple[bool, Dict[str, Any]]:
    """Fetch live model registry status and verified evaluation metrics."""
    return _fetch_models_status_cached()
