import sqlite3
from datetime import datetime

DB_FILE = "cerberus_history.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target TEXT,
            date TEXT,
            report TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_scan(target, report):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute(
        "INSERT INTO scans (target, date, report) VALUES (?, ?, ?)",
        (target, date_str, report)
    )
    conn.commit()
    conn.close()

def get_all_scans():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, target, date FROM scans ORDER BY id DESC")
    scans = cursor.fetchall()
    conn.close()
    return scans

def get_scan_report(scan_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT report FROM scans WHERE id = ?", (scan_id,))
    report = cursor.fetchone()
    conn.close()
    return report[0] if report else None

# Initialiser la base au démarrage
init_db()