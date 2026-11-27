# backend/models.py
import pymysql
import pymysql.cursors
from backend.database import mydatabase
from datetime import datetime
import base64
import binascii
import hashlib
import hmac
import os


PASSWORD_SCHEME = "pbkdf2_sha256"
PASSWORD_ITERATIONS = 600_000


def hash_password(password):
    """Return a salted PBKDF2-SHA256 password hash suitable for storage."""
    if not isinstance(password, str) or not password:
        raise ValueError("Password must not be empty.")
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS)
    return "$".join((
        PASSWORD_SCHEME,
        str(PASSWORD_ITERATIONS),
        base64.b64encode(salt).decode("ascii"),
        base64.b64encode(digest).decode("ascii"),
    ))


def is_password_hash(value):
    return isinstance(value, str) and value.startswith(f"{PASSWORD_SCHEME}$")


def verify_password(password, stored_password):
    """Verify a password without exposing timing information.

    Returns ``(is_valid, needs_upgrade)``. Plaintext entries are supported only
    to migrate existing users after their next successful login.
    """
    if not isinstance(password, str) or not isinstance(stored_password, str):
        return False, False
    if not is_password_hash(stored_password):
        # Legacy plaintext values are upgraded immediately after a valid login.
        return hmac.compare_digest(password, stored_password), True
    try:
        scheme, iterations, salt, expected = stored_password.split("$", 3)
        if scheme != PASSWORD_SCHEME:
            return False, False
        actual = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), base64.b64decode(salt), int(iterations)
        )
        return hmac.compare_digest(actual, base64.b64decode(expected)), False
    except (ValueError, TypeError, UnicodeEncodeError, binascii.Error):
        return False, False


def authenticate_user(username, password):
    """Authenticate a user and transparently migrate a legacy plaintext password."""
    conn = mydatabase()
    if not conn:
        return None
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT user_id, username, password, role, name FROM users WHERE username = %s",
            (username,),
        )
        user = cursor.fetchone()
        if not user:
            return None
        is_valid, needs_upgrade = verify_password(password, user["password"])
        if not is_valid:
            return None
        if needs_upgrade:
            cursor.execute("UPDATE users SET password = %s WHERE user_id = %s", (hash_password(password), user["user_id"]))
            conn.commit()
        user.pop("password", None)
        return user
    except pymysql.Error:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

# ============================================================
# ✅ LOAD DATA FROM ALL TABLES
# ============================================================
def fetch_all_data():
    """
    Load all major tables: inventory, users, maintenance, assignments, and activity logs.
    Returns:
        (users_dict, inventory_list, maintenance_list, assignments_list, logs_list)
    """
    conn = mydatabase()
    if not conn:
        return {}, [], [], [], []

    cursor = conn.cursor()

    # INVENTORY TABLE
    cursor.execute("""
        SELECT device_id AS id, type, brand, model, serial_number, processor, ram, storage, 
               status, location, purchase_date, warranty_expiry, cost, assigned_to, notes, 
               usage_count, total_usage_hours, used_date
        FROM inventory
    """)
    inventory = cursor.fetchall()

    for device in inventory:
        if device.get("status"):
            device["status"] = device["status"].capitalize()
        for date_field in ["purchase_date", "warranty_expiry", "used_date"]:
            if device.get(date_field):
                device[date_field] = str(device[date_field])

    # USERS TABLE
    cursor.execute("SELECT user_id, username, role, name FROM users")
    users = {row["username"]: row for row in cursor.fetchall()}

    # MAINTENANCE TABLE
    cursor.execute("""
        SELECT maintenance_id AS id, device_id, maintenance_type, scheduled_date, 
               status, cost, notes
        FROM maintenance
    """)
    maintenance = cursor.fetchall()
    for m in maintenance:
        if m.get("status"):
            m["status"] = m["status"].capitalize()
        if m.get("scheduled_date"):
            m["scheduled_date"] = str(m["scheduled_date"])

    # ASSIGNMENTS
    cursor.execute("SELECT * FROM assignments")
    assignments = cursor.fetchall()

    # ACTIVITY LOGS
    cursor.execute("SELECT * FROM activity_logs ORDER BY timestamp DESC LIMIT 20")
    logs = cursor.fetchall()

    cursor.close()
    conn.close()
    return users, inventory, maintenance, assignments, logs


# ============================================================
# ✅ SAVE INVENTORY CHANGES
# ============================================================
def save_inventory(inventory):
    """Update all inventory data to database."""
    conn = mydatabase()
    if not conn:
        return
    cursor = conn.cursor()

    for device in inventory:
        cursor.execute("""
            UPDATE inventory 
            SET type=%s, brand=%s, model=%s, serial_number=%s, processor=%s, ram=%s, storage=%s,
                status=%s, location=%s, purchase_date=%s, warranty_expiry=%s, cost=%s,
                assigned_to=%s, notes=%s
            WHERE device_id=%s
        """, (
            device.get("type"), device.get("brand"), device.get("model"),
            device.get("serial_number"), device.get("processor"), device.get("ram"),
            device.get("storage"), device.get("status", "Available").lower(),
            device.get("location"), device.get("purchase_date"), device.get("warranty_expiry"),
            device.get("cost"), device.get("assigned_to"), device.get("notes"), device.get("id")
        ))
    conn.commit()
    cursor.close()
    conn.close()


# ============================================================
# ✅ SAVE USERS
# ============================================================
def save_users(users_dict):
    """Insert or update users in the database."""
    conn = mydatabase()
    if not conn:
        return
    cursor = conn.cursor()

    for username, user in users_dict.items():
        password = user["password"]
        password_hash = password if is_password_hash(password) else hash_password(password)
        cursor.execute("""
            INSERT INTO users (username, password, role, name)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            password=%s, role=%s, name=%s
        """, (
            username, password_hash, user["role"], user.get("name", username),
            password_hash, user["role"], user.get("name", username)
        ))

    conn.commit()
    cursor.close()
    conn.close()


# ============================================================
# ✅ SAVE MAINTENANCE DATA
# ============================================================
def save_maintenance(maintenance_data):
    """Insert or update maintenance records."""
    conn = mydatabase()
    if not conn:
        return
    cursor = conn.cursor()

    for m in maintenance_data:
        db_status = m.get("status", "Pending").lower()
        if m.get("id"):
            cursor.execute("""
                UPDATE maintenance
                SET device_id=%s, maintenance_type=%s, scheduled_date=%s,
                    status=%s, cost=%s, notes=%s
                WHERE maintenance_id=%s
            """, (
                m["device_id"], m["maintenance_type"], m["scheduled_date"],
                db_status, m["cost"], m["notes"], m["id"]
            ))
        else:
            cursor.execute("""
                INSERT INTO maintenance (device_id, maintenance_type, scheduled_date, status, cost, notes)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                m["device_id"], m["maintenance_type"], m["scheduled_date"],
                db_status, m["cost"], m["notes"]
            ))

    conn.commit()
    cursor.close()
    conn.close()


def fetch_inventory():
    """Fetch all non-archived (active) devices from the inventory table."""
    data = []
    try:
        conn = mydatabase()
        if conn:
            # Use DictCursor returns dicts, but we need tuples for the table
            cursor = conn.cursor(pymysql.cursors.Cursor)  # Use regular cursor for tuples
            cursor.execute("""
                SELECT device_id, type, brand, model, processor, ram, storage,
                       status, cost, assigned_to, location, purchase_date,
                       warranty_expiry, notes
                FROM inventory
                WHERE status != 'Damaged Device'
                ORDER BY device_id ASC
            """)
            data = cursor.fetchall()
            cursor.close()
            conn.close()

            print(f"Fetched {len(data)} inventory records")  # Debug
            if data:
                print(f"First record: {data[0]}")  # Debug
    except Exception as e:
        print("Error fetching inventory:", e)
        import traceback
        traceback.print_exc()
    return data


def fetch_maintenance():
    """Fetch devices currently under maintenance."""
    data = []
    try:
        conn = mydatabase()
        if conn:
            cursor = conn.cursor(pymysql.cursors.Cursor)
            cursor.execute("""
                SELECT device_id, type, brand, model, processor, ram, storage, 
                       location, notes, status, COALESCE(assigned_to, '') as assigned_to
                FROM inventory
                WHERE status LIKE '%Maintenance%'
                ORDER BY device_id ASC
            """)
            data = cursor.fetchall()
            cursor.close()
            conn.close()

            print(f"Fetched {len(data)} maintenance records")
            if data:
                print(f"First maintenance record: {data[0]}")
    except Exception as e:
        print("Error fetching maintenance data:", e)
        import traceback
        traceback.print_exc()
    return data


def fetch_logs():
    """Fetch recent activity logs."""
    data = []
    try:
        conn = mydatabase()
        if conn:
            cursor = conn.cursor(pymysql.cursors.Cursor)  # Use tuple cursor
            cursor.execute("""
                SELECT log_id, user_id, action, details, timestamp
                FROM activity_logs
                ORDER BY log_id DESC
            """)
            data = cursor.fetchall()
            cursor.close()
            conn.close()

            print(f"Fetched {len(data)} log records")
    except Exception as e:
        print("Error fetching logs:", e)
        import traceback
        traceback.print_exc()
    return data

def get_usage_statistics():
    """Fetch usage statistics for all devices."""
    data = []
    try:
        conn = mydatabase()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    i.device_id,
                    i.type,
                    i.brand,
                    i.model,
                    i.usage_count,
                    i.total_usage_hours,
                    i.used_date,
                    COALESCE(SUM(CASE 
                        WHEN ul.usage_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY) 
                        THEN ul.usage_hours 
                        ELSE 0 
                    END), 0) as recent_30day_hours
                FROM inventory i
                LEFT JOIN usage_logs ul ON i.device_id = ul.device_id
                WHERE i.status != 'Damaged Device'
                GROUP BY i.device_id
                ORDER BY i.usage_count DESC
            """)
            data = cursor.fetchall()
            cursor.close()
            conn.close()
    except Exception as e:
        print("Error fetching usage statistics:", e)
    return data


def get_device_by_id(device_id):
    """Fetch a single device by ID."""
    try:
        conn = mydatabase()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM inventory WHERE device_id = %s", (device_id,))
            device = cursor.fetchone()
            cursor.close()
            conn.close()
            return device
    except Exception as e:
        print(f"Error fetching device {device_id}:", e)
    return None


def get_inventory_summary():
    """Get summary statistics for inventory."""
    try:
        conn = mydatabase()
        if conn:
            cursor = conn.cursor()

            stats = {}

            cursor.execute("SELECT COUNT(*) as total FROM inventory WHERE status != 'Damaged Device'")
            stats['total'] = cursor.fetchone()['total']

            cursor.execute("SELECT COUNT(*) as available FROM inventory WHERE status = 'Available'")
            stats['available'] = cursor.fetchone()['available']

            cursor.execute("SELECT COUNT(*) as assigned FROM inventory WHERE status = 'Assigned'")
            stats['assigned'] = cursor.fetchone()['assigned']

            cursor.execute("SELECT COUNT(*) as maintenance FROM inventory WHERE status = 'Under Maintenance'")
            stats['maintenance'] = cursor.fetchone()['maintenance']

            cursor.close()
            conn.close()
            return stats
    except Exception as e:
        print("Error fetching inventory summary:", e)
    return {'total': 0, 'available': 0, 'assigned': 0, 'maintenance': 0}


def assign_device(device_id, assigned_to, location=None):
    """Assign a device to a user."""
    try:
        conn = mydatabase()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE inventory 
                SET status = 'Assigned', assigned_to = %s, location = %s
                WHERE device_id = %s
            """, (assigned_to, location, device_id))
            conn.commit()
            cursor.close()
            conn.close()
            return True
    except Exception as e:
        print(f"Error assigning device {device_id}:", e)
    return False


def update_device_status(device_id, new_status):
    """Update device status."""
    try:
        conn = mydatabase()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE inventory 
                SET status = %s
                WHERE device_id = %s
            """, (new_status, device_id))
            conn.commit()
            cursor.close()
            conn.close()
            return True
    except Exception as e:
        print(f"Error updating status for device {device_id}:", e)
    return False

# ============================================================
# ✅ LOG DEVICE USAGE
# ============================================================
def log_device_usage(device_id, user_id, usage_hours, purpose=""):
    """Record a device usage entry and update usage totals."""
    conn = mydatabase()
    if not conn:
        return
    cursor = conn.cursor()

    # Insert usage record
    cursor.execute("""
        INSERT INTO usage_logs (device_id, user_id, usage_date, usage_hours, purpose)
        VALUES (%s, %s, CURDATE(), %s, %s)
    """, (device_id, user_id, usage_hours, purpose))

    # Update inventory summary
    cursor.execute("""
        UPDATE inventory
        SET used_date = CURDATE(),
            usage_count = usage_count + 1,
            total_usage_hours = total_usage_hours + %s
        WHERE device_id = %s
    """, (usage_hours, device_id))

    conn.commit()
    cursor.close()
    conn.close()


# ============================================================
# ✅ LOG ACTIVITY
# ============================================================
def log_activity(user_id, action, details=""):
    """Insert user activity into logs."""
    conn = mydatabase()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO activity_logs (user_id, action, details)
            VALUES (%s, %s, %s)
        """, (user_id, action, details))
        conn.commit()
        cursor.close()
        conn.close()
