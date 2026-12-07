```markdown
# 🐕 Cerberus AI Scanner

Outil de reconnaissance réseau automatisé par IA.

## Concept
Ce projet est un MVP (Minimum Viable Product) d'un agent de sécurité autonome. 
Il combine la puissance de **Nmap** (pour le scan réseau) et d'un **LLM local** (Ollama / Llama 3.2) pour analyser les résultats et générer un rapport de sécurité.

## Installation
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
brew install nmap
```

## Utilisation
```bash
python cerberus.py
```

## Roadmap
- [x] Scan Nmap basique
- [x] Analyse IA (via Ollama)
- [ ] Ajout de l'outil `nuclei` (détection de CVE)
- [ ] Mémoire persistante (Knowledge Graph)
```

---