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
    if not keyword or service in ["tcpwrapped", "unknown"]:
        return []
    url = f"https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch={keyword}"
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()
        cves = []
        for item in data.get("vulnerabilities", [])[:5]: 
            cve_id = item["cve"]["id"]
            desc = next((d["value"] for d in item["cve"]["descriptions"] if d["lang"] == "en"), "")
            cves.append(f"- {cve_id}: {desc[:200]}...")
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

def analyze_with_ai(scan_result, cve_data):
    cve_text = "\n".join(cve_data) if cve_data else "Aucune CVE trouvée."
    
    prompt = f"""
    Tu es Cerberus, un expert en cybersécurité. 
    Voici le résultat d'un scan Nmap et les vulnérabilités (CVE) RÉELLES trouvées.
    
    Scan :
    {scan_result}
    
    CVE :
    {cve_text}

    Rédige un rapport professionnel concis listant les services, les CVE et des recommandations. 
    Cite UNIQUEMENT les CVE fournies.
    """
    payload = {"model": MODEL, "prompt": prompt, "stream": False}
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=180)
        response.raise_for_status()
        return response.json().get("response", "Pas de réponse.")
    except Exception as e:
        return f"Erreur IA : {e}"

def perform_full_scan(target: str) -> dict:
    """Fonction principale appelée par l'API."""
    scan_output = run_nmap(target)
    if "Erreur" in scan_output:
        return {"status": "error", "message": scan_output}
        
    services = extract_services(scan_output)
    all_cves = []
    for port, service, version in services:
        cves = search_cve(service, version)
        if cves:
            all_cves.extend(cves)
            
    report = analyze_with_ai(scan_output, all_cves)
    return {"status": "success", "target": target, "report": report, "raw_nmap": scan_output}