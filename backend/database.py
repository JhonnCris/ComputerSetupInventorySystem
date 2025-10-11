#backend - Database
import mysql.connector
from mysql.connector import Error

def mydatabase():
    """Establish connection to MySQL database"""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="computerinventorydatabase"
        )
        return conn
    except Error as e:
        print(f"❌ Database connection error: {e}")
        return None
