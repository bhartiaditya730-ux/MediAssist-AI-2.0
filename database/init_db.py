"""
Database Initialization Script for Healthcare Assistance System

This script safely executes the corrected healthcare_database.sql against MySQL 8.0:
- Connects using credentials from .env
- Creates healthcare_db if not exists
- Executes all CREATE TABLE IF NOT EXISTS statements
- Executes idempotent seed data insertion (INSERT IGNORE)
- Verifies all 9 tables, keys, and indexes
"""

import os
import re
import mysql.connector
from dotenv import load_dotenv

# Load environment configuration
load_dotenv(r"D:\python_ml_project\.env")

HOST = os.getenv("MYSQL_HOST", "localhost")
PORT = int(os.getenv("MYSQL_PORT", "3306"))
USER = os.getenv("MYSQL_USER", "root")
PASSWORD = os.getenv("MYSQL_PASSWORD", "")
DATABASE = os.getenv("MYSQL_DATABASE", "healthcare_db")


def split_sql_statements(sql_text: str):
    """
    Split SQL script into individual executable statements.
    Accurately handles single quotes, double quotes, backticks, and comments
    so semicolons inside string literals are NOT treated as terminators.
    """
    statements = []
    current = []
    in_single_quote = False
    in_double_quote = False
    in_backtick = False
    in_line_comment = False
    in_block_comment = False
    i = 0
    n = len(sql_text)

    while i < n:
        c = sql_text[i]
        next_c = sql_text[i + 1] if i + 1 < n else ""

        # Handle line comments (-- ...)
        if in_line_comment:
            if c == "\n":
                in_line_comment = False
            i += 1
            continue

        # Handle block comments (/* ... */)
        if in_block_comment:
            if c == "*" and next_c == "/":
                in_block_comment = False
                i += 2
                continue
            i += 1
            continue

        # Detect comment starts outside string literals
        if not in_single_quote and not in_double_quote and not in_backtick:
            if c == "-" and next_c == "-":
                in_line_comment = True
                i += 2
                continue
            if c == "/" and next_c == "*":
                in_block_comment = True
                i += 2
                continue
            if c == ";":
                stmt = "".join(current).strip()
                if stmt:
                    statements.append(stmt)
                current = []
                i += 1
                continue

        # Toggle string quote states
        if c == "'" and not in_double_quote and not in_backtick:
            # Handle escaped quote ''
            if in_single_quote and next_c == "'":
                current.append(c)
                current.append(next_c)
                i += 2
                continue
            in_single_quote = not in_single_quote
        elif c == '"' and not in_single_quote and not in_backtick:
            in_double_quote = not in_double_quote
        elif c == "`" and not in_single_quote and not in_double_quote:
            in_backtick = not in_backtick

        current.append(c)
        i += 1

    tail = "".join(current).strip()
    if tail:
        statements.append(tail)
    return statements


def main():
    print(f"Connecting to MySQL instance at {HOST}:{PORT}...")
    conn = mysql.connector.connect(
        host=HOST,
        port=PORT,
        user=USER,
        password=PASSWORD
    )
    cursor = conn.cursor()

    # Step 1: Verify version
    cursor.execute("SELECT VERSION()")
    version = cursor.fetchone()[0]
    print(f"Connected successfully to MySQL version: {version}")

    # Step 2: Create database if not exists
    cursor.execute(
        f"CREATE DATABASE IF NOT EXISTS `{DATABASE}` "
        f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
    )
    conn.commit()
    print(f"Database `{DATABASE}` verified / created.")

    # Select target database
    cursor.execute(f"USE `{DATABASE}`")

    # Step 3: Read and split SQL schema file
    sql_file = r"D:\python_ml_project\database\healthcare_database.sql"
    with open(sql_file, "r", encoding="utf-8") as f:
        sql_content = f.read()

    statements = split_sql_statements(sql_content)
    print(f"Executing {len(statements)} statements from {os.path.basename(sql_file)}...")

    for idx, stmt in enumerate(statements, 1):
        # Skip redundant CREATE DATABASE / USE statements
        upper = stmt.strip().upper()
        if upper.startswith("CREATE DATABASE") or upper.startswith("USE "):
            continue
        try:
            cursor.execute(stmt)
        except Exception as e:
            print(f"Error executing statement #{idx}:\n{stmt[:100]}...\nDetails: {e}")
            raise

    conn.commit()
    print("All SQL statements executed successfully.")

    # Step 4: Verification
    cursor.execute("SHOW TABLES")
    tables = [row[0] for row in cursor.fetchall()]
    print(f"\nExisting tables ({len(tables)}): {tables}")

    expected_tables = [
        "users",
        "patient_profiles",
        "health_records",
        "prediction_history",
        "disease_information",
        "medicine_information",
        "health_precautions",
        "wellness_guidance",
        "hospitals"
    ]

    all_found = all(t in tables for t in expected_tables)
    print(f"All 9 expected tables present: {all_found}")

    # Verify row counts in seed tables
    print("\nTable Row Counts:")
    for t in expected_tables:
        cursor.execute(f"SELECT COUNT(*) FROM `{t}`")
        count = cursor.fetchone()[0]
        print(f"  - {t}: {count} row(s)")

    # Verify foreign keys
    cursor.execute("""
        SELECT TABLE_NAME, COLUMN_NAME, CONSTRAINT_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME
        FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA = %s AND REFERENCED_TABLE_NAME IS NOT NULL
    """, (DATABASE,))
    fk_list = cursor.fetchall()
    print(f"\nForeign Keys ({len(fk_list)}):")
    for fk in fk_list:
        print(f"  - Table {fk[0]}.{fk[1]} -> References {fk[3]}.{fk[4]} (Constraint: {fk[2]})")

    # Verify FULLTEXT and B-tree indexes
    cursor.execute("""
        SELECT TABLE_NAME, INDEX_NAME, INDEX_TYPE, COLUMN_NAME, SUB_PART
        FROM INFORMATION_SCHEMA.STATISTICS
        WHERE TABLE_SCHEMA = %s
        ORDER BY TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX
    """, (DATABASE,))
    indexes = cursor.fetchall()
    print(f"\nIndexes verified ({len(indexes)} index column definitions).")

    cursor.close()
    conn.close()
    print("\nDatabase initialization and verification completed successfully!")


if __name__ == "__main__":
    main()
