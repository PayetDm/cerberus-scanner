import sqlite3
from datetime import datetime, timedelta

DB_FILE = "cerberus_history.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    # 🆕 Ajout de la colonne score
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            target TEXT,
            date TEXT,
            score INTEGER,
            report TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_scan(user_email, target, score, report):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute(
        "INSERT INTO scans (user_email, target, date, score, report) VALUES (?, ?, ?, ?, ?)",
        (user_email, target, date_str, score, report)
    )
    conn.commit()
    conn.close()

def get_all_scans(user_email):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    # On récupère aussi le score
    cursor.execute(
        "SELECT id, target, date, score FROM scans WHERE user_email = ? ORDER BY id ASC", 
        (user_email,)
    )
    scans = cursor.fetchall()
    conn.close()
    return scans

def get_scan_report(scan_id, user_email):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT report FROM scans WHERE id = ? AND user_email = ?", 
        (scan_id, user_email)
    )
    report = cursor.fetchone()
    conn.close()
    return report[0] if report else None

def count_user_scans(user_email):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM scans WHERE user_email = ?", (user_email,))
    count = cursor.fetchone()[0]
    conn.close()
    return count

init_db()

def init_trial_db():
    """Crée une table pour suivre les essais gratuits par IP."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trial_scans (
            ip_hash TEXT PRIMARY KEY,
            last_scan_date TEXT
        )
    """)
    conn.commit()
    conn.close()

def has_used_trial(ip_hash: str) -> bool:
    """Vérifie si cette IP a déjà utilisé son essai gratuit (valable 24h)."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT last_scan_date FROM trial_scans WHERE ip_hash = ?", (ip_hash,))
    result = cursor.fetchone()
    conn.close()

    if result:
        last_scan = datetime.fromisoformat(result[0])
        # On considère que l'essai est "consommé" pendant 24h
        if datetime.now() - last_scan < timedelta(hours=24):
            return True
        else:
            # Si plus de 24h, on supprime l'ancienne entrée pour permettre un nouvel essai
            conn = sqlite3.connect(DB_FILE)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM trial_scans WHERE ip_hash = ?", (ip_hash,))
            conn.commit()
            conn.close()
    return False

def record_trial_scan(ip_hash: str):
    """Enregistre qu'un essai a été utilisé pour cette IP."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    date_str = datetime.now().isoformat()
    cursor.execute(
        "INSERT OR REPLACE INTO trial_scans (ip_hash, last_scan_date) VALUES (?, ?)",
        (ip_hash, date_str)
    )
    conn.commit()
    conn.close()

init_trial_db() # Appelle cette fonction au démarrage