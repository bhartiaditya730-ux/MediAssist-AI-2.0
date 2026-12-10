"""
Secure One-Time Admin Bootstrap Script.
Reads ADMIN_BOOTSTRAP_NAME, ADMIN_BOOTSTRAP_EMAIL, and ADMIN_BOOTSTRAP_PASSWORD
from environment variables (or prompts interactively) without hardcoding credentials
or printing secrets to logs.
"""

import getpass
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from dotenv import load_dotenv
load_dotenv()

from backend.database import execute_query, execute_update
from backend.services.auth import hash_password
from database.migrate_rbac_portals import run_migration


def bootstrap_admin() -> None:
    run_migration()
    name = (os.getenv("ADMIN_BOOTSTRAP_NAME") or "System Administrator").strip()
    email = (os.getenv("ADMIN_BOOTSTRAP_EMAIL") or "").strip().lower()
    password = os.getenv("ADMIN_BOOTSTRAP_PASSWORD") or ""

    if not email:
        email = input("Enter admin email: ").strip().lower()
    if not password:
        password = getpass.getpass("Enter admin password (min 8 chars): ")

    if not email or "@" not in email:
        raise ValueError("Valid admin email is required.")
    if len(password) < 8:
        raise ValueError("Admin password must be at least 8 characters.")

    existing = execute_query("SELECT user_id, role FROM users WHERE LOWER(email) = %s", (email,))
    if existing:
        print(f"Admin bootstrap skipped: account already exists (user_id={existing[0]['user_id']}, role={existing[0]['role']}).")
        return

    pw_hash = hash_password(password)
    execute_update(
        "INSERT INTO users (name, email, password_hash, role, is_active) VALUES (%s, %s, %s, 'admin', 1)",
        (name, email, pw_hash),
    )
    print("Admin account created securely. (Credentials not logged.)")


if __name__ == "__main__":
    bootstrap_admin()
