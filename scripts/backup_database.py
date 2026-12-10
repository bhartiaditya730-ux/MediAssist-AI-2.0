"""
Repeatable MySQL Database Backup Script for MediAssist AI (healthcare_db).
Uses environment-configured credentials via backend.database (no hardcoded passwords).
Exports schema DDL, deterministic row inserts, row-count metadata, and SHA-256 checksum.
"""

import argparse
from datetime import date, datetime, timezone
from decimal import Decimal
import hashlib
import json
import os
import sys
from typing import Any, Dict, List

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.database import close_connection, get_connection


def _sql_literal(conn, val: Any) -> str:
    if val is None:
        return "NULL"
    if isinstance(val, bool):
        return "1" if val else "0"
    if isinstance(val, (int, float, Decimal)):
        return str(val)
    if isinstance(val, (datetime, date)):
        return f"'{val.isoformat(sep=' ') if isinstance(val, datetime) else val.isoformat()}'"
    if isinstance(val, (bytes, bytearray)):
        return "X'" + bytes(val).hex() + "'"
    text = str(val)
    # Escape backslashes and single quotes safely for SQL literal output
    escaped = text.replace("\\", "\\\\").replace("'", "\\'").replace("\r", "\\r").replace("\n", "\\n").replace("\0", "\\0")
    return f"'{escaped}'"


def create_backup(output_dir: str) -> Dict[str, Any]:
    os.makedirs(output_dir, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%SZ")
    sql_path = os.path.join(output_dir, f"healthcare_db_backup_{ts}.sql")
    meta_path = os.path.join(output_dir, f"healthcare_db_backup_{ts}.meta.json")
    sha_path = sql_path + ".sha256"

    conn = get_connection()
    cur = conn.cursor()
    table_counts: Dict[str, int] = {}
    try:
        cur.execute("SELECT DATABASE()")
        db_name = cur.fetchone()[0]
        cur.execute("SHOW TABLES")
        tables: List[str] = [row[0] for row in cur.fetchall()]

        with open(sql_path, "w", encoding="utf-8") as f:
            f.write(f"-- MediAssist AI Logical Backup | db={db_name} | utc={ts}\n")
            f.write("SET FOREIGN_KEY_CHECKS=0;\n\n")

            for tbl in tables:
                cur.execute(f"SHOW CREATE TABLE `{tbl}`")
                create_ddl = cur.fetchone()[1]
                f.write(f"-- Table: {tbl}\n")
                f.write(f"DROP TABLE IF EXISTS `{tbl}`;\n")
                f.write(f"{create_ddl};\n\n")

                cur.execute(f"SELECT * FROM `{tbl}`")
                rows = cur.fetchall()
                col_names = [desc[0] for desc in cur.description]
                table_counts[tbl] = len(rows)

                if rows:
                    cols_sql = ", ".join(f"`{c}`" for c in col_names)
                    batch_size = 200
                    for i in range(0, len(rows), batch_size):
                        batch = rows[i : i + batch_size]
                        vals_sql = []
                        for r in batch:
                            literals = ", ".join(_sql_literal(conn, v) for v in r)
                            vals_sql.append(f"({literals})")
                        f.write(f"INSERT INTO `{tbl}` ({cols_sql}) VALUES\n  " + ",\n  ".join(vals_sql) + ";\n")
                    f.write("\n")

            f.write("SET FOREIGN_KEY_CHECKS=1;\n")
    finally:
        close_connection(conn, cur)

    sha256 = hashlib.sha256()
    with open(sql_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha256.update(chunk)
    digest = sha256.hexdigest()

    with open(sha_path, "w", encoding="utf-8") as f:
        f.write(f"{digest}  {os.path.basename(sql_path)}\n")

    meta = {
        "created_utc": ts,
        "sql_file": os.path.basename(sql_path),
        "sha256": digest,
        "table_count": len(tables),
        "total_rows": sum(table_counts.values()),
        "table_counts": table_counts,
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    return {"sql_path": sql_path, "meta_path": meta_path, "sha_path": sha_path, "meta": meta}


def main():
    parser = argparse.ArgumentParser(description="Create verified logical backup of healthcare_db.")
    parser.add_argument("--output-dir", default=os.path.join(PROJECT_ROOT, "backups"))
    args = parser.parse_args()
    result = create_backup(args.output_dir)
    print(f"BACKUP_OK | file={result['sql_path']} | tables={result['meta']['table_count']} | rows={result['meta']['total_rows']} | sha256={result['meta']['sha256'][:16]}...")


if __name__ == "__main__":
    main()
