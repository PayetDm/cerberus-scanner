import logging
import re
import sqlite3
from datetime import datetime, timedelta

from apscheduler.schedulers.background import BackgroundScheduler

from database import DB_FILE, save_scan
from scanner import perform_full_scan

logger = logging.getLogger(__name__)

# Intervalle en heures par fréquence
FREQUENCY_HOURS = {
    "daily": 24,
    "weekly": 24 * 7,
    "monthly": 24 * 30,
}

scheduler = BackgroundScheduler()


# ==========================================
# LOGIQUE MÉTIER
# ==========================================
def get_due_assets():
    """
    Retourne la liste des assets (id, user_email, target) à scanner maintenant.
    Un asset est "dû" si :
    - Il a une fréquence active (pas 'disabled')
    - Il n'a jamais été scanné, OU
    - Le dernier scan date de plus que l'intervalle de sa fréquence
    """
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.id, a.user_email, a.target, a.scan_frequency,
               (SELECT date FROM scans WHERE user_email = a.user_email AND target = a.target ORDER BY id DESC LIMIT 1) as last_scan_date
        FROM assets a
        WHERE a.scan_frequency != 'disabled' AND a.verified = 1
    """)
    rows = cursor.fetchall()
    conn.close()

    due = []
    now = datetime.now()

    for asset_id, user_email, target, freq, last_scan_date in rows:
        if freq not in FREQUENCY_HOURS:
            continue

        # Jamais scanné → à scanner
        if not last_scan_date:
            due.append((asset_id, user_email, target))
            continue

        # Sinon, comparer à l'intervalle
        try:
            last_dt = datetime.strptime(last_scan_date, "%Y-%m-%d %H:%M")
            if now - last_dt >= timedelta(hours=FREQUENCY_HOURS[freq]):
                due.append((asset_id, user_email, target))
        except ValueError:
            logger.warning(f"Date invalide pour asset #{asset_id} : {last_scan_date}")

    return due


def _extract_score(report: str):
    """Extrait le score du rapport généré par l'IA."""
    match = re.search(r'\[SCORE\]\s*(\d+)', report)
    return int(match.group(1)) if match else None


def run_scheduled_scans():
    """
    Job exécuté périodiquement par APScheduler.
    Séquence les scans un par un (pas de parallélisme pour rester simple).
    """
    logger.info("🕐 Vérification des scans à effectuer...")

    try:
        due = get_due_assets()
    except Exception as e:
        logger.exception(f"Erreur critique dans get_due_assets : {e}")
        return

    if not due:
        logger.info("✅ Aucun scan à effectuer.")
        return

    logger.info(f"📋 {len(due)} scan(s) à effectuer.")

    for asset_id, user_email, target in due:
        try:
            logger.info(f"🚀 Scan automatique : {target} (user: {user_email})")
            result = perform_full_scan(target)

            if result["status"] == "error":
                logger.error(f"❌ Échec scan {target} : {result.get('message')}")
                continue

            score = _extract_score(result["report"]) or 50
            save_scan(user_email, result["target"], score, result["report"])
            logger.info(f"✅ Scan terminé : {target} → score {score}/100")

            # 🔔 TODO Étape B : logique d'alerte Discord ici
            # _maybe_send_alert(user_email, target, score, result["report"])

        except Exception as e:
            logger.exception(f"❌ Erreur lors du scan de {target} : {e}")


# ==========================================
# DÉMARRAGE / ARRÊT (appelés par FastAPI lifespan)
# ==========================================
def start_scheduler():
    """Démarre le scheduler. Vérifie toutes les heures."""
    scheduler.add_job(
        run_scheduled_scans,
        trigger="interval",
        hours=1,
        id="scheduled_scans",
        replace_existing=True,
        max_instances=1,  # 🛡️ Empêche 2 exécutions simultanées
        coalesce=True,    # Si le job a raté plusieurs fois, on ne rejoue qu'une fois
    )
    scheduler.start()
    logger.info("🕐 Scheduler démarré (vérification toutes les heures).")


def stop_scheduler():
    """Arrête le scheduler proprement."""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("🕐 Scheduler arrêté.")