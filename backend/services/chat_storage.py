"""
MySQL Conversation Storage Service for AI Healthcare Chatbot.
Enforces user ownership on all session and message operations using parameterized SQL.
"""

import json
import logging
from typing import Any, Dict, List, Optional
from backend.database import execute_query, execute_update

logger = logging.getLogger(__name__)


def ensure_chat_tables() -> None:
    """Safely create chat_sessions and chat_messages tables if they do not exist."""
    create_sessions = """
    CREATE TABLE IF NOT EXISTS chat_sessions (
        session_id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        session_title VARCHAR(255) NOT NULL DEFAULT 'New Health Consultation',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        INDEX idx_chat_sessions_user (user_id, updated_at),
        CONSTRAINT fk_chat_sessions_user
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """
    create_messages = """
    CREATE TABLE IF NOT EXISTS chat_messages (
        message_id INT AUTO_INCREMENT PRIMARY KEY,
        session_id INT NOT NULL,
        user_id INT NOT NULL,
        role ENUM('user', 'assistant') NOT NULL,
        message_content TEXT NOT NULL,
        source_metadata TEXT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_chat_messages_session (session_id, created_at),
        INDEX idx_chat_messages_user (user_id),
        CONSTRAINT fk_chat_messages_session
            FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
        CONSTRAINT fk_chat_messages_user
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """
    execute_update(create_sessions)
    execute_update(create_messages)


def verify_user_exists(user_id: int) -> bool:
    rows = execute_query("SELECT user_id FROM users WHERE user_id = %s", (user_id,))
    return bool(rows)


def create_session(user_id: int, title: str = "New Health Consultation") -> int:
    ensure_chat_tables()
    clean_title = (title or "New Health Consultation").strip()[:200]
    execute_update(
        "INSERT INTO chat_sessions (user_id, session_title) VALUES (%s, %s)",
        (user_id, clean_title),
    )
    rows = execute_query(
        "SELECT session_id FROM chat_sessions WHERE user_id = %s ORDER BY session_id DESC LIMIT 1",
        (user_id,),
    )
    return int(rows[0]["session_id"])


def list_user_sessions(user_id: int) -> List[Dict[str, Any]]:
    ensure_chat_tables()
    rows = execute_query(
        """
        SELECT session_id, user_id, session_title, created_at, updated_at
        FROM chat_sessions
        WHERE user_id = %s
        ORDER BY updated_at DESC, session_id DESC
        """,
        (user_id,),
    )
    for r in rows:
        for k in ("created_at", "updated_at"):
            if r.get(k):
                r[k] = r[k].strftime("%Y-%m-%d %H:%M:%S")
            else:
                r[k] = ""
    return rows


def get_owned_session(session_id: int, user_id: int) -> Optional[Dict[str, Any]]:
    ensure_chat_tables()
    rows = execute_query(
        """
        SELECT session_id, user_id, session_title, created_at, updated_at
        FROM chat_sessions
        WHERE session_id = %s AND user_id = %s
        """,
        (session_id, user_id),
    )
    if not rows:
        return None
    r = rows[0]
    for k in ("created_at", "updated_at"):
        r[k] = r[k].strftime("%Y-%m-%d %H:%M:%S") if r.get(k) else ""
    return r


def get_session_messages(session_id: int, user_id: int) -> Optional[List[Dict[str, Any]]]:
    if not get_owned_session(session_id, user_id):
        return None
    rows = execute_query(
        """
        SELECT message_id, session_id, user_id, role, message_content, source_metadata, created_at
        FROM chat_messages
        WHERE session_id = %s AND user_id = %s
        ORDER BY message_id ASC
        """,
        (session_id, user_id),
    )
    for r in rows:
        r["created_at"] = r["created_at"].strftime("%Y-%m-%d %H:%M:%S") if r.get("created_at") else ""
        raw_meta = r.get("source_metadata")
        if raw_meta:
            try:
                r["source_metadata"] = json.loads(raw_meta)
            except Exception:
                r["source_metadata"] = []
        else:
            r["source_metadata"] = []
    return rows


def save_message(
    session_id: int,
    user_id: int,
    role: str,
    content: str,
    source_metadata: Optional[List[Dict[str, Any]]] = None,
) -> None:
    meta_json = json.dumps(source_metadata or [])
    execute_update(
        """
        INSERT INTO chat_messages (session_id, user_id, role, message_content, source_metadata)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (session_id, user_id, role, content, meta_json),
    )
    execute_update(
        "UPDATE chat_sessions SET updated_at = NOW() WHERE session_id = %s AND user_id = %s",
        (session_id, user_id),
    )


def update_session_title_if_default(session_id: int, user_id: int, first_message: str) -> None:
    snippet = (first_message or "Health Consultation").strip().replace("\n", " ")[:60]
    if len((first_message or "").strip()) > 60:
        snippet += "..."
    execute_update(
        """
        UPDATE chat_sessions
        SET session_title = %s
        WHERE session_id = %s AND user_id = %s AND session_title = 'New Health Consultation'
        """,
        (snippet, session_id, user_id),
    )


def delete_session(session_id: int, user_id: int) -> bool:
    ensure_chat_tables()
    rows_affected = execute_update(
        "DELETE FROM chat_sessions WHERE session_id = %s AND user_id = %s",
        (session_id, user_id),
    )
    return rows_affected > 0
