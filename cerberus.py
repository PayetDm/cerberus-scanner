import subprocess
import json
import requests
import sys

# ==========================================
# CONFIGURATION
# ==========================================
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:3b" # Ton modèle local
TARGET = "scanme.nmap.org" # Cible de test légale (fournie par Nmap)

def run_nmap(target):
    """Lance un scan Nmap et retourne le résultat brut."""
    print(f"\n[*] 🐕 Cerberus lance le scan Nmap sur {target}...")
    try:
        # -sV : Détection de version des services
        # -T4 : Accélère le scan (mode agressif mais stable)
        result = subprocess.run(
            ["nmap", "-sV", "-T4", target],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout
    except FileNotFoundError:
        print("[!] Erreur : Nmap n'est pas installé sur votre machine.")
        print("    Installez-le avec : brew install nmap")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print(f"[!] Erreur lors du scan Nmap : {e}")
        return None

def analyze_with_ai(scan_result):
    """Envoie le résultat brut à Ollama pour analyse."""
    print("\n[*] 🧠 Envoi des résultats à l'IA (Ollama) pour analyse...")
    
    prompt = f"""
    Tu es Cerberus, un expert en cybersécurité (Red Team). 
    Voici le résultat brut d'un scan Nmap. 
    Analyse-le et identifie les services ouverts.
    Pour chaque service, indique s'il y a des risques potentiels, des versions obsolètes ou des mauvaises configurations évidentes.
    Sois concis et professionnel. Rédige un rapport structuré.

    Résultat du scan :
    {scan_result}
    """

    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        response.raise_for_status()
        result = response.json()
        return result.get("response", "Pas de réponse de l'IA.")
    except requests.exceptions.ConnectionError:
        return "Erreur : Impossible de se connecter à Ollama. Est-il bien lancé ?"
    except Exception as e:
        return f"Erreur inattendue avec l'IA : {e}"

if __name__ == "__main__":
    print("="*50)
    print("🐕 CERBERUS AI - Outil de Reconnaissance Autonome")
    print("="*50)
    
    # 1. Scan Nmap
    scan_output = run_nmap(TARGET)
    
    if scan_output:
        print("\n--- RÉSULTAT BRUT NMAP ---")
        # On affiche les 15 premières lignes pour ne pas spammer le terminal
        print("\n".join(scan_output.split("\n")[:15]) + "\n... [Suite masquée] ...")
        
        # 2. Analyse IA
        print("\n" + "="*50)
        print("🧠 RAPPORT DE L'IA (CERBERUS BRAIN)")
        print("="*50)
        ai_report = analyze_with_ai(scan_output)
        print(ai_report)
    else:
        print("\n[!] Le scan a échoué. Arrêt du programme.")