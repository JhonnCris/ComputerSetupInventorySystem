import pymysql


def mydatabase():
    """
    Establish connection to MySQL database using PyMySQL.
    Returns:
        Connection object if successful, otherwise None.
    """
    try:
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="",
            database="computerinventorydatabase",
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )

        if conn.open:
            return conn
    except pymysql.Error as e:
        print(f"❌ Database connection error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

    return None