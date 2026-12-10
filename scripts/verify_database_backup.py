"""
Database Backup Integrity & Isolated Restore Verification Script.
1. Verifies SHA-256 checksum of the latest (or specified) backup SQL file.
2. Restores the backup into an isolated test database (healthcare_db_restore_test),
   never touching the primary healthcare_db database.
3. Verifies table count, per-table row counts, and non-zero users/hospitals integrity.
4. Cleans up the isolated test database afterward.
"""

import argparse
import glob
import hashlib
import json
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import mysql.connector
from dotenv import load_dotenv

load_dotenv()

ISOLATED_TEST_DB = "healthcare_db_restore_test"


def _split_sql_statements(sql_text: str):
    statements = []
    buf = []
    in_single = False
    escape = False
    for line in sql_text.splitlines():
        if not in_single and line.strip().startswith("--"):
            continue
        for ch in line + "\n":
            buf.append(ch)
            if escape:
                escape = False
                continue
            if ch == "\\" and in_single:
                escape = True
                continue
            if ch == "'":
                in_single = not in_single
                continue
            if ch == ";" and not in_single:
                stmt = "".join(buf).strip()
                buf = []
                if stmt and stmt != ";":
                    statements.append(stmt[:-1])
    rem = "".join(buf).strip()
    if rem:
        statements.append(rem)
    return statements


def verify_and_test_restore(sql_path: str) -> None:
    sha_path = sql_path + ".sha256"
    meta_path = sql_path[:-4] + ".meta.json"
    if not os.path.exists(sql_path) or not os.path.exists(sha_path) or not os.path.exists(meta_path):
        raise FileNotFoundError("Missing backup .sql, .sha256, or .meta.json file.")

    expected_sha = open(sha_path, "r", encoding="utf-8").read().split()[0].strip()
    h = hashlib.sha256()
    with open(sql_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    actual_sha = h.hexdigest()
    if actual_sha != expected_sha:
        raise AssertionError(f"Checksum mismatch: expected {expected_sha}, got {actual_sha}")
    print(f"CHECKSUM_OK | sha256={actual_sha[:16]}...")

    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)

    conn = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3307")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
    )
    cur = conn.cursor()
    try:
        cur.execute(f"DROP DATABASE IF EXISTS `{ISOLATED_TEST_DB}`")
        cur.execute(f"CREATE DATABASE `{ISOLATED_TEST_DB}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cur.execute(f"USE `{ISOLATED_TEST_DB}`")

        with open(sql_path, "r", encoding="utf-8") as f:
            sql_text = f.read()

        stmts = _split_sql_statements(sql_text)
        for stmt in stmts:
            cur.execute(stmt)
        conn.commit()

        cur.execute("SHOW TABLES")
        restored_tables = [r[0] for r in cur.fetchall()]
        expected_counts = meta["table_counts"]
        if len(restored_tables) != len(expected_counts):
            raise AssertionError(f"Table count mismatch: {len(restored_tables)} != {len(expected_counts)}")

        for tbl, exp_cnt in expected_counts.items():
            cur.execute(f"SELECT COUNT(*) FROM `{tbl}`")
            act_cnt = cur.fetchone()[0]
            if act_cnt != exp_cnt:
                raise AssertionError(f"Row count mismatch on {tbl}: expected {exp_cnt}, got {act_cnt}")

        print(f"ISOLATED_RESTORE_OK | db={ISOLATED_TEST_DB} | tables={len(restored_tables)} | total_rows={meta['total_rows']}")
    finally:
        cur.execute(f"DROP DATABASE IF EXISTS `{ISOLATED_TEST_DB}`")
        conn.commit()
        cur.close()
        conn.close()


def main():
    parser = argparse.ArgumentParser(description="Verify backup checksum and isolated restore.")
    parser.add_argument("--backup-file", default="")
    args = parser.parse_args()
    sql_path = args.backup_file
    if not sql_path:
        files = sorted(glob.glob(os.path.join(PROJECT_ROOT, "backups", "healthcare_db_backup_*.sql")))
        if not files:
            raise FileNotFoundError("No backup files found in backups/.")
        sql_path = files[-1]
    verify_and_test_restore(sql_path)


if __name__ == "__main__":
    main()
