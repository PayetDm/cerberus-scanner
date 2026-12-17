import logging
import re
import sqlite3
from datetime import datetime, timedelta

import requests
from apscheduler.schedulers.background import BackgroundScheduler

from database import (
    DB_FILE, save_scan,
    add_alert, get_pending_alerts, mark_alert_sent, mark_alert_failed,
    get_user_webhook, get_previous_scan_score
)
from scanner import perform_full_scan

logger = logging.getLogger(__name__)

# Intervalle en heures par fréquence
FREQUENCY_HOURS = {
    "daily": 24,
    "weekly": 24 * 7,
    "monthly": 24 * 30,
}

# Seuils pour la détection d'alertes
CRITICAL_THRESHOLD = 40
DROP_THRESHOLD = 15

scheduler = BackgroundScheduler()


# ==========================================
# LOGIQUE MÉTIER : SÉLECTION DES SCANS DUS
# ==========================================
def get_due_assets():
    """
    Retourne la liste des assets (id, user_email, target) à scanner maintenant.
    Un asset est "dû" si :
    - Il a une fréquence active (pas 'disabled')
    - Il est vérifié (verified = 1)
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

        if not last_scan_date:
            due.append((asset_id, user_email, target))
            continue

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


# ==========================================
# DÉTECTION D'ALERTES (transitions d'état)
# ==========================================
def _detect_alerts(user_email, target, prev_score, new_score):
    """
    Détecte les transitions qui méritent une alerte.
    Anti-fatigue : on n'alerte que sur les VRAIS changements d'état.
    """
    if prev_score is None:
        return  # Premier scan = baseline, pas d'alerte

    # 1. Entrée en état critique
    if new_score < CRITICAL_THRESHOLD and prev_score >= CRITICAL_THRESHOLD:
        add_alert(
            user_email, target,
            "critical_entered", "critical",
            f"🚨 Alerte critique : le score de {target} est tombé à {new_score}/100. "
            f"Des vulnérabilités critiques ont été détectées. Une action immédiate est recommandée."
        )
        return

    # 2. Sortie d'état critique (résolution)
    if prev_score < CRITICAL_THRESHOLD and new_score >= CRITICAL_THRESHOLD:
        add_alert(
            user_email, target,
            "critical_resolved", "info",
            f"✅ Bonne nouvelle : le score de {target} est remonté à {new_score}/100. "
            f"La situation critique est résolue."
        )
        return

    # 3. Chute significative (warning)
    if prev_score - new_score >= DROP_THRESHOLD and new_score >= CRITICAL_THRESHOLD:
        add_alert(
            user_email, target,
            "score_drop", "warning",
            f"⚠️ Le score de {target} a chuté de {prev_score} à {new_score} (-{prev_score - new_score} points). "
            f"Vérifiez les nouvelles vulnérabilités détectées."
        )


# ==========================================
# JOB 1 : SCAN DES ASSETS DUS
# ==========================================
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

            # Récupérer le score précédent AVANT le scan
            prev_score = get_previous_scan_score(user_email, target)

            result = perform_full_scan(target)
            if result["status"] == "error":
                logger.error(f"❌ Échec scan {target} : {result.get('message')}")
                continue

            score = _extract_score(result["report"]) or 50
            save_scan(user_email, result["target"], score, result["report"])
            logger.info(f"✅ Scan terminé : {target} → score {score}/100")

            # Détection d'alertes (anti-fatigue)
            _detect_alerts(user_email, target, prev_score, score)

        except Exception as e:
            logger.exception(f"❌ Erreur lors du scan de {target} : {e}")


# ==========================================
# JOB 2 : DISPATCHER D'ALERTES VERS DISCORD
# ==========================================
def dispatch_pending_alerts():
    """Envoie les alertes en attente via les webhooks Discord configurés."""
    logger.info("📬 Vérification des alertes à envoyer...")

    try:
        pending = get_pending_alerts()
    except Exception as e:
        logger.exception(f"Erreur lecture alerts : {e}")
        return

    if not pending:
        logger.info("✅ Aucune alerte en attente.")
        return

    logger.info(f"📋 {len(pending)} alerte(s) à envoyer.")

    SEVERITY_COLORS = {
        "critical": 0xff4b4b,
        "warning": 0xfaa61a,
        "info": 0x27c93f,
    }

    for alert_id, user_email, target, alert_type, severity, message, created_at in pending:
        webhook_url = get_user_webhook(user_email)
        if not webhook_url:
            logger.warning(f"⚠️ Pas de webhook pour {user_email}, alerte {alert_id} → failed.")
            mark_alert_failed(alert_id)
            continue

        payload = {
            "embeds": [{
                "title": f"Cerbervs — {target}",
                "description": message,
                "color": SEVERITY_COLORS.get(severity, 0x888888),
                "footer": {"text": "Cerbervs • Surveillance continue"},
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }]
        }

        try:
            r = requests.post(webhook_url, json=payload, timeout=10)
            if r.status_code in (200, 204):
                mark_alert_sent(alert_id)
                logger.info(f"✅ Alerte {alert_id} envoyée à {user_email}")
            else:
                mark_alert_failed(alert_id)
                logger.warning(f"⚠️ Discord a répondu {r.status_code} pour l'alerte {alert_id}")
        except Exception as e:
            mark_alert_failed(alert_id)
            logger.exception(f"❌ Erreur d'envoi alerte {alert_id} : {e}")


# ==========================================
# DÉMARRAGE / ARRÊT (appelés par FastAPI lifespan)
# ==========================================
def start_scheduler():
    """Démarre le scheduler avec 2 jobs : scans (1h) et alertes (1min)."""
    scheduler.add_job(
        run_scheduled_scans,
        trigger="interval",
        hours=1,
        id="scheduled_scans",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    scheduler.add_job(
        dispatch_pending_alerts,
        trigger="interval",
        minutes=1,
        id="alert_dispatcher",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    scheduler.start()
    logger.info("🕐 Scheduler démarré (scans: 1h, alertes: 1min).")


def stop_scheduler():
    """Arrête le scheduler proprement."""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("🕐 Scheduler arrêté.")