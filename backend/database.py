"""
MySQL Database Connection Module

This file handles the connection to the MySQL database.
It creates a connection pool for efficient database access.

How it works:
1. Reads database configuration from environment variables
2. Creates a connection to MySQL using mysql-connector-python
3. Provides a function to get a database cursor for queries
4. Provides a function to close the connection

Important: Passwords are never stored in this file.
They are read from environment variables for security.
"""

import os
import time
from mysql.connector import Error, PoolError
import mysql.connector
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Database configuration from environment variables
DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DATABASE", "healthcare_db"),
    "pool_name": "healthcare_pool",
    "pool_size": 20,
    "pool_reset_session": True
}


def get_connection():
    """
    Create and return a connection to the MySQL database.

    Returns:
        mysql.connector.connection: A MySQL connection object

    Raises:
        Error: If connection to MySQL fails
    """
    for attempt in range(4):
        try:
            connection = mysql.connector.connect(**DB_CONFIG)
            if connection.is_connected():
                return connection
        except PoolError:
            if attempt == 3:
                raise
            time.sleep(0.02 * (attempt + 1))
        except Error as e:
            print(f"Error connecting to MySQL database: {e}")
            raise


def get_cursor(connection):
    """
    Get a cursor from the database connection for executing queries.

    Args:
        connection: MySQL connection object

    Returns:
        mysql.connector.cursor: A cursor object
    """
    return connection.cursor(dictionary=True)


def close_connection(connection, cursor=None):
    """
    Close the database connection and cursor.

    Args:
        connection: MySQL connection object
        cursor: MySQL cursor object (optional)
    """
    try:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
    except Error as e:
        print(f"Error closing connection: {e}")


def execute_query(query, params=None):
    """
    Execute a SQL query and return the results.

    Args:
        query: SQL query string
        params: Query parameters (optional)

    Returns:
        list: List of dictionaries representing query results
    """
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = get_cursor(connection)
        cursor.execute(query, params)
        results = cursor.fetchall()
        return results
    except Error as e:
        print(f"Error executing query: {e}")
        return []
    finally:
        close_connection(connection, cursor)


def execute_update(query, params=None):
    """
    Execute an UPDATE, INSERT, or DELETE query.

    Args:
        query: SQL query string
        params: Query parameters (optional)

    Returns:
        int: Number of affected rows, or -1 if error
    """
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = get_cursor(connection)
        cursor.execute(query, params)
        connection.commit()
        return cursor.rowcount
    except Error as e:
        print(f"Error executing update: {e}")
        if connection:
            connection.rollback()
        return -1
    finally:
        close_connection(connection, cursor)