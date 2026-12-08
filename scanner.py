import subprocess
import requests
import re
import os
from groq import Groq
from dotenv import load_dotenv

# Charger les variables depuis le fichier .env
load_dotenv()

# ==========================================
# CONFIGURATION GROQ
# ==========================================
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    print("⚠️ ATTENTION : La clé GROQ_API_KEY est introuvable. Vérifie ton fichier .env")

client = Groq(api_key=GROQ_API_KEY)

# Le modèle le plus performant du tier gratuit pour le raisonnement et le code
MODEL = "openai/gpt-oss-120b"

def run_nmap(target):
    try:
        result = subprocess.run(["nmap", "-sV", "-T4", target], capture_output=True, text=True, check=True, timeout=300)
        return result.stdout
    except Exception as e:
        return f"Erreur Nmap : {e}"

def run_nuclei(target_url):
    """Lance Nuclei sur une URL cible."""
    print(f"[*] Lancement de Nuclei sur {target_url}...")
    try:
        result = subprocess.run(
            ["nuclei", "-u", target_url, "-silent", "-severity", "low,medium,high,critical"],
            capture_output=True, 
            text=True, 
            check=True, 
            timeout=300
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Erreur Nuclei : {e}"
    except subprocess.TimeoutExpired:
        return "Erreur Nuclei : Timeout (le scan a pris trop de temps)."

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
    except Exception:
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
    Tu es Cerberus Guardian, un expert en cybersécurité.
    Voici les résultats de tes outils d'analyse :

    1. Scan Nmap (Ports et services) :
    {scan_result}

    2. Vulnérabilités connues (CVE) par service :
    {cve_context}

    3. Résultats de Nuclei (Failles web spécifiques) :
    {nuclei_result if nuclei_result else "Aucune faille web détectée par Nuclei."}

    ⚠️ RÈGLES STRICTES DE SÉCURITÉ ⚠️ :
    1. Ne confonds pas les services.
    2. Si un service n'a pas de CVE, dis "Aucune faille connue répertoriée".
    3. N'INVENTE JAMAIS de scripts bash complexes ou de liens de téléchargement.
    4. Pour les mises à jour, utilise UNIQUEMENT la commande générique : `sudo apt update && sudo apt upgrade`.
    5. Sois bref, professionnel et actionnable.

    Rédige un rapport structuré avec ce format :
    ### 🚨 [Nom du service] (Port [X])
    - **Faille** : ...
    - **Recommandation** : ...

    Rédige UNIQUEMENT le rapport final en Markdown, ne recopie pas ces règles.
    """

    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Tu es Cerberus Guardian, un assistant de sécurité qui fournit des rapports de vulnérabilités concis et actionnables."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2,
            max_tokens=1500
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Erreur lors de l'appel à l'API Groq : {e}"

def perform_full_scan(target: str) -> dict:
    """Fonction principale appelée par l'API FastAPI."""
    scan_output = run_nmap(target)
    if "Erreur" in scan_output:
        return {"status": "error", "message": scan_output}
        
    services = extract_services(scan_output)
    
    # 1. Mapping des CVE
    mapped_cves = {}
    for port, service, version in services:
        service_name = f"{service} ({version})"
        cves = search_cve(service, version)
        mapped_cves[service_name] = cves

    # 2. Lancement de Nuclei (seulement si un port web est ouvert)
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