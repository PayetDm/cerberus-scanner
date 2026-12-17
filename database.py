# ==========================================
# STDLIB
# ==========================================
import secrets
import sqlite3
from datetime import datetime, timedelta

DB_FILE = "cerberus_history.db"

# ==========================================
# 1. INITIALISATION DES TABLES
# ==========================================
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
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

def init_trial_db():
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

def init_schedule_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS schedules (
            user_email TEXT PRIMARY KEY,
            frequency TEXT,
            target TEXT
        )
    """)
    conn.commit()
    conn.close()

def init_assets_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            target TEXT NOT NULL,
            date_added TEXT NOT NULL,
            scan_frequency TEXT DEFAULT 'weekly',
            verified INTEGER DEFAULT 0,
            verification_code TEXT,
            UNIQUE(user_email, target)
        )
    """)
    # Migrations safe pour BDD existantes
    cursor.execute("PRAGMA table_info(assets)")
    columns = [row[1] for row in cursor.fetchall()]
    if 'scan_frequency' not in columns:
        cursor.execute("ALTER TABLE assets ADD COLUMN scan_frequency TEXT DEFAULT 'weekly'")
    if 'verified' not in columns:
        cursor.execute("ALTER TABLE assets ADD COLUMN verified INTEGER DEFAULT 0")
    if 'verification_code' not in columns:
        cursor.execute("ALTER TABLE assets ADD COLUMN verification_code TEXT")
    conn.commit()
    conn.close()

def update_asset_frequency(user_email, asset_id, frequency):
    """Met à jour la fréquence de scan d'un asset."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE assets SET scan_frequency = ? WHERE id = ? AND user_email = ?",
        (frequency, asset_id, user_email)
    )
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0

# ==========================================
# 2. FONCTIONS SCANS
# ==========================================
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
    cursor.execute("""
            SELECT COUNT(*) FROM scans 
            WHERE user_email = ? 
            AND date >= datetime('now', '-30 days')
        """, (user_email,))
    count = cursor.fetchone()[0]
    conn.close()
    return count

# ==========================================
# 3. FONCTIONS ESSAI GRATUIT (IP)
# ==========================================
def has_used_trial(ip_hash: str) -> bool:
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT last_scan_date FROM trial_scans WHERE ip_hash = ?", (ip_hash,))
    result = cursor.fetchone()
    conn.close()

    if result:
        last_scan = datetime.fromisoformat(result[0])
        if datetime.now() - last_scan < timedelta(hours=24):
            return True
        else:
            conn = sqlite3.connect(DB_FILE)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM trial_scans WHERE ip_hash = ?", (ip_hash,))
            conn.commit()
            conn.close()
    return False

def record_trial_scan(ip_hash: str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    date_str = datetime.now().isoformat()
    cursor.execute(
        "INSERT OR REPLACE INTO trial_scans (ip_hash, last_scan_date) VALUES (?, ?)",
        (ip_hash, date_str)
    )
    conn.commit()
    conn.close()

# ==========================================
# 4. FONCTIONS SCHEDULE
# ==========================================
def get_schedule(user_email):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT frequency, target FROM schedules WHERE user_email = ?", (user_email,))
    res = cursor.fetchone()
    conn.close()
    if res: return {"frequency": res[0], "target": res[1]}
    return {"frequency": "disabled", "target": ""}

def save_schedule(user_email, frequency, target):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO schedules (user_email, frequency, target) VALUES (?, ?, ?)",
        (user_email, frequency, target)
    )
    conn.commit()
    conn.close()

# ==========================================
# 5. FONCTIONS ASSETS (INVENTAIRE)
# ==========================================
def add_asset(user_email, target):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    code = f"cerbervs-verify-{secrets.token_hex(8)}"  # 🆕 Génération du code
    try:
        cursor.execute(
            "INSERT INTO assets (user_email, target, date_added, verified, verification_code) VALUES (?, ?, ?, 0, ?)",
            (user_email, target, date_str, code)  # 🆕 code dans le tuple
        )
        conn.commit()
        asset_id = cursor.lastrowid
        conn.close()
        return asset_id
    except sqlite3.IntegrityError:
        conn.close()
        return None

def remove_asset(user_email, asset_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM assets WHERE id = ? AND user_email = ?", (asset_id, user_email))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0

def get_user_assets(user_email):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.id, a.target, a.date_added, a.scan_frequency,
               a.verified, a.verification_code,
               (SELECT score FROM scans WHERE user_email = a.user_email AND target = a.target ORDER BY id DESC LIMIT 1) as last_score,
               (SELECT date FROM scans WHERE user_email = a.user_email AND target = a.target ORDER BY id DESC LIMIT 1) as last_scan_date
        FROM assets a
        WHERE a.user_email = ?
        ORDER BY a.id DESC
    """, (user_email,))
    assets = cursor.fetchall()
    conn.close()
    return assets

def verify_asset(user_email, asset_id):
    """Marque un asset comme vérifié."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE assets SET verified = 1 WHERE id = ? AND user_email = ?",
        (asset_id, user_email)
    )
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0

# ==========================================
# 6. APPEL DES INITIALISATIONS
# ==========================================
init_db()
init_trial_db()
init_schedule_db()
init_assets_db()

# ==========================================
# 7. MOYENNE DES SCORES (BENCHMARK)
# ==========================================
def get_benchmark_avg():
    """Moyenne des scores de tous les scans (tous utilisateurs confondus)."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT AVG(score) FROM scans WHERE score IS NOT NULL")
    result = cursor.fetchone()[0]
    conn.close()
    return round(result, 1) if result is not None else None

# ==========================================
# ALERTES (Discord & co)
# ==========================================
USERS_DB_FILE = "users.db"  # On a besoin de la BDD users pour les webhooks

def init_alerts_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            target TEXT NOT NULL,
            type TEXT NOT NULL,
            severity TEXT NOT NULL,
            message TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TEXT NOT NULL,
            sent_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def init_users_webhook_column():
    """Ajoute la colonne discord_webhook_url à la table users si elle n'existe pas."""
    conn = sqlite3.connect(USERS_DB_FILE)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in cursor.fetchall()]
    if 'discord_webhook_url' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN discord_webhook_url TEXT")
        print("✅ Migration : colonne discord_webhook_url ajoutée.")
    conn.commit()
    conn.close()

def add_alert(user_email, target, alert_type, severity, message):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO alerts (user_email, target, type, severity, message, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (user_email, target, alert_type, severity, message, now)
    )
    conn.commit()
    conn.close()

def get_pending_alerts():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, user_email, target, type, severity, message, created_at
        FROM alerts WHERE status = 'pending' ORDER BY id ASC
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows

def mark_alert_sent(alert_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("UPDATE alerts SET status = 'sent', sent_at = ? WHERE id = ?", (now, alert_id))
    conn.commit()
    conn.close()

def mark_alert_failed(alert_id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE alerts SET status = 'failed' WHERE id = ?", (alert_id,))
    conn.commit()
    conn.close()

def get_user_webhook(user_email):
    conn = sqlite3.connect(USERS_DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT discord_webhook_url FROM users WHERE email = ?", (user_email,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

def set_user_webhook(user_email, webhook_url):
    conn = sqlite3.connect(USERS_DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET discord_webhook_url = ? WHERE email = ?", (webhook_url, user_email))
    conn.commit()
    conn.close()

def get_previous_scan_score(user_email, target):
    """Retourne le score du dernier scan pour un asset (avant le prochain scan)."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT score FROM scans WHERE user_email = ? AND target = ? ORDER BY id DESC LIMIT 1",
        (user_email, target)
    )
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

def get_scan_meta(scan_id: int, user_email: str):
    """Retourne (target, date) pour un scan donné, ou None."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT target, date FROM scans WHERE id = ? AND user_email = ?",
        (scan_id, user_email)
    )
    row = cursor.fetchone()
    conn.close()
    return row if row else None

# Appels des initialisations
init_alerts_db()
init_users_webhook_column()