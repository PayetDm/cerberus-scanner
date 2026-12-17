# ==========================================
# STDLIB
# ==========================================
import os
import re
import subprocess
import threading

# ==========================================
# THIRD-PARTY
# ==========================================
import requests
from dotenv import load_dotenv
from groq import Groq

# 🆕 Sémaphore : maximum 3 scans simultanés pour éviter de saturer le serveur
scan_semaphore = threading.Semaphore(3)

# 🆕 User-Agent identifié pour ne pas être bloqué par les WAF
CERBERVS_USER_AGENT = "Cerbervs/1.0 (security scan; contact@cerbervs.fr)"
load_dotenv()

# ==========================================
# CONFIGURATION GROQ
# ==========================================
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    print("⚠️ ATTENTION : La clé GROQ_API_KEY est introuvable. Vérifie ton fichier .env")

client = Groq(api_key=GROQ_API_KEY)
MODEL = "openai/gpt-oss-120b"

def run_nmap(target):
    with scan_semaphore:  # 🆕 Limite à 3 scans simultanés
        try:
            result = subprocess.run(
                ["nmap", "-sV", "-T4", "-Pn", "--script-args", f"http.useragent={CERBERVS_USER_AGENT}", target],
                capture_output=True, text=True, check=True, timeout=300
            )
            return result.stdout
        except subprocess.TimeoutExpired:
            return "Erreur Nmap : Timeout (le site met trop de temps à répondre)."
        except Exception as e:  #  noqa : BLE001
            return f"Erreur Nmap : {e}"

def run_nuclei(target_url):
    with scan_semaphore:  # 🆕 Limite à 3 scans simultanés
        print(f"[*] Lancement de Nuclei sur {target_url}...")
        try:
            result = subprocess.run(
                ["nuclei", "-u", target_url, "-silent", "-severity", "low,medium,high,critical",
                 "-H", f"User-Agent: {CERBERVS_USER_AGENT}"],
                capture_output=True, text=True, check=True, timeout=300
            )
            return result.stdout
        except subprocess.TimeoutExpired:
            return "Erreur Nuclei : Timeout."
        except subprocess.CalledProcessError as e:
            return f"Erreur Nuclei : {e}"

def clean_version(service, version):
    version = re.sub(r'\(.*?\)', '', version)
    match = re.search(r'(Apache httpd|OpenSSH|nginx|Ncat|Nping)\s+([\d\.]+[a-z0-9]*)', version, re.IGNORECASE)
    if match:
        return f"{match.group(1)} {match.group(2)}"
    return " ".join(version.split()[:2]).strip()

def search_cve(service, version):
    keyword = clean_version(service, version)
    if not keyword or service in ["tcpwrapped", "unknown", "filtered"]:
        return []
        
    url = f"https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch={keyword}"
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()
        cves = []
        for item in data.get("vulnerabilities", [])[:3]:
            cve_id = item["cve"]["id"]
            desc = next((d["value"] for d in item["cve"]["descriptions"] if d["lang"] == "en"), "")
            cves.append(f"{cve_id}: {desc[:150]}...")
        return cves
    except Exception:  #   noqa : BLE001
        return []

def extract_services(scan_output):
    services = []
    for line in scan_output.split("\n"):
        if "open" in line and "tcp" in line:
            parts = line.split()
            if len(parts) >= 4:
                services.append((parts[0], parts[2], " ".join(parts[3:])))
    return services

def analyze_with_ai(scan_result, mapped_cves, nuclei_result):
    cve_context = ""
    for service, cves in mapped_cves.items():
        cve_context += f"\nService : {service}\n"
        if cves:
            cve_context += "CVE trouvées :\n" + "\n".join([f"- {cve}" for cve in cves]) + "\n"
        else:
            cve_context += "CVE trouvées : Aucune.\n"

    prompt = f"""
    Tu es Cerbervs Guardian, un expert en cybersécurité. Tu dois générer un rapport à deux niveaux :
    - Un niveau "Exécutif" (pour le dirigeant, sans jargon).
    - Un niveau "Technique" (pour les experts IT, avec les détails et commandes).

    Voici les résultats des scans :
    {scan_result}
    {cve_context}
    {nuclei_result if nuclei_result else "Aucune faille web détectée."}

    Tu DOIS structurer ta réponse EXACTEMENT comme suit (ne mets pas de texte avant ou après) :

    [SCORE]
    (Donne une note globale sur 100. 100 = parfait, 0 = critique.)

    [RESUME]
    (Explique en 2 ou 3 phrases simples si l'infrastructure est sécurisée ou non, sans utiliser de jargon technique.)

    [PROBLEMES]
    (Liste à puces des problèmes de sécurité détectés : ports exposés, services obsolètes, CVE identifiées, mauvaises configurations. Sois factuel et précis. NE DONNE PAS de commandes de correction ni de solutions dans cette section.)

    [ACTIONS_PRIORITAIRES]
    (Liste à puces des 3 actions les plus urgentes à réaliser avec des termes simples.)

    [DETAILS_TECHNIQUES]
    (Ici, rédige le rapport technique complet avec les titres "### 🚨 [Nom du service] (Port [X])", les CVE exactes, les descriptions de failles et les commandes bash de remédiation.)
    """

    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "Tu es Cerbervs Guardian, un assistant de sécurité."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=1500
        )
        return completion.choices[0].message.content
    except Exception as e:  # noqa: BLE001
        return f"Erreur lors de l'appel à l'API Groq : {e}"

def perform_full_scan(target: str) -> dict:
    scan_output = run_nmap(target)
    if "Erreur" in scan_output:
        return {"status": "error", "message": scan_output}
        
    services = extract_services(scan_output)
    
    mapped_cves = {}
    for port, service, version in services:
        service_name = f"{service} ({version})"
        cves = search_cve(service, version)
        mapped_cves[service_name] = cves

    nuclei_result = ""
    for port, service, version in services:
        if "http" in service or port in ["80/tcp", "443/tcp"]:
            protocol = "https" if port == "443/tcp" else "http"
            clean_target = target.replace("http://", "").replace("https://", "").split("/")[0]
            target_url = f"{protocol}://{clean_target}"
            nuclei_result += run_nuclei(target_url)
            break 
            
    report = analyze_with_ai(scan_output, mapped_cves, nuclei_result)
    return {"status": "success", "target": target, "report": report, "raw_nmap": scan_output}