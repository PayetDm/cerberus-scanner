# ==========================================
# STDLIB
# ==========================================
import subprocess
import requests
import sys
import re

# ==========================================
# CONFIGURATION
# ==========================================
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:3b"
TARGET = "scanme.nmap.org" 

def run_nmap(target):
    print(f"\n[*] 🐕 Cerberus lance le scan Nmap sur {target}...")
    try:
        result = subprocess.run(["nmap", "-sV", "-T4", target], capture_output=True, text=True, check=True)
        return result.stdout
    except Exception as e:
        print(f"[!] Erreur Nmap : {e}")
        return None

def clean_version(service, version):
    """Extrait uniquement le nom du produit et sa version (ex: Apache 2.4.7)."""
    # On enlève les infos d'OS entre parenthèses
    version = re.sub(r'\(.*?\)', '', version)
    
    # On cherche un nom de produit connu suivi d'un numéro de version
    match = re.search(r'(Apache httpd|OpenSSH|nginx|Ncat|Nping)\s+([\d\.]+[a-z0-9]*)', version, re.IGNORECASE)
    if match:
        return f"{match.group(1)} {match.group(2)}"
        
    # Fallback : on prend les 2 premiers mots
    parts = version.split()
    return " ".join(parts[:2]).strip()

def search_cve(service, version):
    keyword = clean_version(service, version)
    if not keyword or service in ["tcpwrapped", "unknown"]:
        return []
    
    print(f"    [🔍] Recherche NVD pour : '{keyword}'...")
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
            
        if cves:
            print(f"      ✅ {len(cves)} CVE(s) trouvée(s).")
        else:
            print(f"      ❌ Aucune CVE trouvée.")
            
        return cves
    except Exception as e:
        print(f"      [!] Erreur API NVD : {e}")
        return []

def extract_services(scan_output):
    print("[*] 🔎 Extraction des services détectés...")
    services = []
    for line in scan_output.split("\n"):
        if "open" in line and "tcp" in line:
            parts = line.split()
            if len(parts) >= 4:
                port = parts[0]
                service = parts[2]
                version = " ".join(parts[3:]) if len(parts) > 3 else "Inconnue"
                services.append((port, service, version))
    return services

def analyze_with_ai(scan_result, cve_data):
    print("\n[*] 🧠 Analyse finale par l'IA (Ollama)...")
    
    if not cve_data:
        cve_text = "Aucune CVE n'a été trouvée dans la base NVD pour ces versions."
    else:
        cve_text = "\n".join(cve_data)

    prompt = f"""
    Tu es Cerberus, un expert en cybersécurité. 
    Voici le résultat d'un scan Nmap et les vulnérabilités (CVE) RÉELLES trouvées sur la base de données NVD.
    
    Résultat du scan :
    {scan_result}

    Liste des CVE réelles trouvées :
    {cve_text}

    ⚠️ RÈGLES STRICTES ⚠️ :
    1. Tu ne dois citer QUE les CVE fournies dans la liste ci-dessus.
    2. Ne mentionne pas de failles qui ne sont pas dans la liste.
    3. Rédige un rapport professionnel et concis.

    Rapport :
    """

    payload = {"model": MODEL, "prompt": prompt, "stream": False}

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=180)
        response.raise_for_status()
        return response.json().get("response", "Pas de réponse.")
    except Exception as e:
        return f"Erreur avec l'IA : {e}"

if __name__ == "__main__":
    print("="*50)
    print("🐕 CERBERUS AI - Outil de Reconnaissance Autonome v0.4")
    print("="*50)
    
    scan_output = run_nmap(TARGET)
    
    if scan_output:
        services = extract_services(scan_output)
        all_cves = []
        
        for port, service, version in services:
            print(f"  -> Port {port} ({service}) : {version}")
            cves = search_cve(service, version)
            if cves:
                all_cves.extend(cves)
        
        print("\n" + "="*50)
        print("🧠 RAPPORT FINAL DE CERBERUS")
        print("="*50)
        ai_report = analyze_with_ai(scan_output, all_cves)
        print(ai_report)