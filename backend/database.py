import os

import pymysql


def _database_settings():
    """Read database settings from the environment, not source code."""
    return {
        "host": os.getenv("CSIS_DB_HOST", "localhost"),
        "port": int(os.getenv("CSIS_DB_PORT", "3306")),
        "user": os.getenv("CSIS_DB_USER", "root"),
        "password": os.getenv("CSIS_DB_PASSWORD", ""),
        "database": os.getenv("CSIS_DB_NAME", "computerinventorydatabase"),
    }


def mydatabase():
    """
    Establish connection to MySQL database using PyMySQL.
    Returns:
        Connection object if successful, otherwise None.
    """
    try:
        conn = pymysql.connect(
            **_database_settings(),
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor,
            connect_timeout=10,
            read_timeout=10,
            write_timeout=10,
        )

        if conn.open:
            return conn
    except pymysql.Error as e:
        print(f"Database connection error: {e}")
    except Exception as e:
        print(f"Unexpected database error: {e}")

    return None
