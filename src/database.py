# src/database.py

import sqlite3

DB_PATH = "data/maintenance.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def get_all_logs():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT record_id, machine_id, operating_status, failure_description FROM maintenance_records")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_maintenance_schedule():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT machine_id, factory_id, timestamp, operating_status,
               maintenance_type, scheduled_maintenance_date, maintenance_description
        FROM maintenance_records
        ORDER BY scheduled_maintenance_date ASC
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_machine_history(machine_id, factory_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM maintenance_records
        WHERE machine_id=? AND factory_id=?
        ORDER BY timestamp DESC
        LIMIT 10
    """, (machine_id, factory_id))
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    conn.close()
    return rows, columns
