# ==========================================
# STDLIB
# ==========================================
import time
import os
import requests
import re # 🆕 Pour la détection locale
from groq import Groq
from dotenv import load_dotenv
from urllib.parse import unquote

load_dotenv()

# Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
LOG_FILE = "access.log"

client = Groq(api_key=GROQ_API_KEY)
MODEL = "llama-3.1-8b-instant" 

def send_discord_alert(log_line, reason):
    payload = {
        "content": f"🚨 **ALERTE CERBERUS** 🚨\n**Raison :** {reason}\n**Log :** `{log_line}`"
    }
    try:
        requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=5)
        print("[🔥] Alerte envoyée sur Discord !")
    except Exception as e:
        print(f"[!] Erreur d'envoi Discord : {e}")

def analyze_log_with_ai(log_line):
    decoded_log = unquote(log_line)
    
    # 🛡️ COUCHE 1 : Détection locale (Regex) pour contourner les filtres de l'API
    motifs_attaques = [
        r"\.\./",           # Directory Traversal
        r"OR\s+1=1",        # SQL Injection
        r"<script>",        # XSS
        r"UNION\s+SELECT",  # SQL Injection
        r"etc/passwd"       # LFI
    ]
    
    for motif in motifs_attaques:
        if re.search(motif, decoded_log, re.IGNORECASE):
            return f"MALVEILLANT: Attaque détectée localement (motif: {motif})"

    # 🧠 COUCHE 2 : Si le Regex ne trouve rien, on demande à l'IA pour les cas subtils
    prompt = f"""
    Analyse ce log. Est-ce une attaque ? 
    Log : {decoded_log}
    Réponds par "OUI" ou "NON".
    """
    
    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "Tu es un système de sécurité. Réponds par OUI ou NON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.0, 
            max_tokens=10
        )
        raw_response = completion.choices[0].message.content.strip()
        
        # Si l'API renvoie vide (filtre de sécurité), on considère que c'est suspect
        if not raw_response:
            return "MALVEILLANT: Contenu bloqué par le filtre de sécurité de l'API"
            
        return raw_response
    except Exception as e:
        return f"ERREUR_IA: {e}"

def monitor_logs():
    print(f"[*] 👁️ Cerberus Sentinel démarre la surveillance de {LOG_FILE}...")
    
    if not os.path.exists(LOG_FILE):
        open(LOG_FILE, 'w').close()

    with open(LOG_FILE, "r") as f:
        f.seek(0, os.SEEK_END)
        
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.5)
                continue
            
            line = line.strip()
            if line:
                print(f"[*] Nouveau log détecté : {line[:50]}...")
                verdict = analyze_log_with_ai(line)
                
                if "MALVEILLANT" in verdict.upper() or "OUI" in verdict.upper():
                    print(f"[🚨] Menace détectée : {verdict}")
                    send_discord_alert(line, verdict)
                else:
                    print(f"[✅] Trafic normal (Verdict: {verdict}).")

if __name__ == "__main__":
    monitor_logs()