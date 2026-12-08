import subprocess
import requests
import re

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:3b"

def run_nmap(target):
    try:
        result = subprocess.run(["nmap", "-sV", "-T4", target], capture_output=True, text=True, check=True, timeout=300)
        return result.stdout
    except Exception as e:
        return f"Erreur Nmap : {e}"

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
        for item in data.get("vulnerabilities", [])[:3]: # On prend les 3 premières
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

def analyze_with_ai(scan_result, mapped_cves):
    # On transforme le dictionnaire de CVE en texte lisible pour l'IA
    cve_context = ""
    for service, cves in mapped_cves.items():
        cve_context += f"\nService : {service}\n"
        if cves:
            cve_context += "CVE trouvées :\n" + "\n".join([f"- {cve}" for cve in cves]) + "\n"
        else:
            cve_context += "CVE trouvées : Aucune.\n"

    prompt = f"""
    Tu es Cerberus Guardian, un expert en cybersécurité.
    Voici le résultat d'un scan Nmap :
    {scan_result}

    Voici les vulnérabilités (CVE) trouvées pour CHAQUE service :
    {cve_context}

    ⚠️ RÈGLES STRICTES ⚠️ :
    1. Ne confonds pas les services. Une CVE trouvée pour Apache ne doit pas être attribuée à SSH.
    2. Si un service n'a pas de CVE dans la liste, dis "Aucune faille connue répertoriée" pour ce service.
    3. Pour chaque faille, donne la commande exacte de remédiation (ex: `sudo apt update`).

    Rédige un rapport structuré avec ce format :
    ### 🚨 [Nom du service] (Port [X])
    - **Faille** : ...
    - **Solution** : ...
    Rédige UNIQUEMENT le rapport final en Markdown, ne recopie pas ces règles.
    """

    payload = {"model": MODEL, "prompt": prompt, "stream": False}
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=180)
        response.raise_for_status()
        return response.json().get("response", "Pas de réponse.")
    except Exception as e:
        return f"Erreur IA : {e}"

def perform_full_scan(target: str) -> dict:
    scan_output = run_nmap(target)
    if "Erreur" in scan_output:
        return {"status": "error", "message": scan_output}
        
    services = extract_services(scan_output)
    
    # 📦 NOUVEAU : On crée un dictionnaire pour lier Service -> CVE
    mapped_cves = {}
    for port, service, version in services:
        service_name = f"{service} ({version})"
        cves = search_cve(service, version)
        mapped_cves[service_name] = cves
            
    report = analyze_with_ai(scan_output, mapped_cves)
    return {"status": "success", "target": target, "report": report, "raw_nmap": scan_output}