"""
Safe, Idempotent MySQL Migration for Smart Hospital Finder (Task 3).
Preserves all existing columns and records in `hospitals`.
"""

import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from backend.database import execute_query, execute_update

NEW_COLUMNS = [
    ("latitude", "DECIMAL(9,6) NULL"),
    ("longitude", "DECIMAL(9,6) NULL"),
    ("hospital_type", "VARCHAR(100) NULL"),
    ("services", "TEXT NULL"),
    ("facilities", "TEXT NULL"),
    ("is_demo", "TINYINT(1) NOT NULL DEFAULT 1"),
    ("verification_status", "VARCHAR(32) NOT NULL DEFAULT 'demo_unverified'"),
    ("source_name", "VARCHAR(150) NULL"),
    ("source_url", "VARCHAR(255) NULL"),
    ("last_verified_at", "TIMESTAMP NULL"),
]

NEW_INDEXES = [
    ("idx_hospitals_active_demo", "CREATE INDEX idx_hospitals_active_demo ON hospitals (is_active, is_demo)"),
    ("idx_hospitals_verif", "CREATE INDEX idx_hospitals_verif ON hospitals (verification_status)"),
]


def migrate_hospitals_table() -> None:
    existing_cols = {
        r["COLUMN_NAME"].lower()
        for r in execute_query(
            """
            SELECT COLUMN_NAME
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'hospitals'
            """
        )
    }

    added_cols = []
    for col_name, col_def in NEW_COLUMNS:
        if col_name.lower() not in existing_cols:
            execute_update(f"ALTER TABLE hospitals ADD COLUMN `{col_name}` {col_def}")
            added_cols.append(col_name)

    existing_idxs = {
        r["INDEX_NAME"].lower()
        for r in execute_query(
            """
            SELECT INDEX_NAME
            FROM information_schema.STATISTICS
            WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'hospitals'
            """
        )
    }

    added_idxs = []
    for idx_name, ddl in NEW_INDEXES:
        if idx_name.lower() not in existing_idxs:
            execute_update(ddl)
            added_idxs.append(idx_name)

    # Mark existing 5 seeded sample records explicitly as unverified demo data (do not invent coordinates)
    execute_update(
        """
        UPDATE hospitals
        SET is_demo = 1,
            verification_status = 'demo_unverified',
            source_name = COALESCE(source_name, 'Seeded Academic Demo Data')
        WHERE hospital_id IN (1, 2, 3, 4, 5)
        """
    )

    print(f"Migration complete. Added columns: {added_cols} | Added indexes: {added_idxs}")


if __name__ == "__main__":
    migrate_hospitals_table()
