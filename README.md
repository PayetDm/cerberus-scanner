# 🐕 Cerbervs — Plateforme de Sécurité Nouvelle Génération

> **La plateforme de sécurité qui comprend votre infrastructure, corrige vos failles, prouve votre conformité et anticipe les menaces.**

Cerbervs n'est pas un simple scanner de vulnérabilités. C'est un **partenaire de sécurité** conçu pour les PME françaises et européennes qui n'ont pas de DSI dédiée.

![Python](https://img.shields.io/badge/Python-3.15-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)
![Groq](https://img.shields.io/badge/Groq-Llama%203.3%2070B-orange)
![Nmap](https://img.shields.io/badge/Nmap-7.993-green)
![Nuclei](https://img.shields.io/badge/Nuclei-latest-red)
![Security](https://img.shields.io/badge/Security-JWT%20%7C%20RBAC-red)
![Status](https://img.shields.io/badge/Status-MVP%20avanc%C3%A9-yellow)

---

## 🎯 Vision du Produit

**Positionnement** : SaaS Premium à **99 €/mois**.
**Cible** : PME françaises/européennes sans DSI interne, sensibles au RGPD, à la CNIL et à la doctrine ANSSI.

---

## 🏗️ Architecture Technique

### Stack
| Domaine | Technologie |
|---|---|
| **Backend** | FastAPI (Python 3.15), SQLite (migration Postgres prévue) |
| **Frontend** | HTML/CSS/JS natif (modules ES6), design "Dark Liquid Glass" |
| **Moteur de Scan** | Nmap + Nuclei (avec Semaphore(3) + User-Agent Cerbervs) |
| **IA** | Groq (Llama 3.3 70B) |
| **Scheduler** | APScheduler (BackgroundScheduler, cycle horaire) |
| **Sécurité** | JWT (python-jose), bcrypt (passlib), verrouillage par IP + vérification de propriété |

### Architecture Frontend (modulaire)

```
landing/
├── index.html              # Landing Page (Hero, Features, Tarifs, Footer)
├── console.html            # Console de scan
├── dashboard.html          # Espace client
├── style.css               # Design "Dark Liquid Glass"
├── logo.png
└── js/
    ├── config.js           # API_URL, constantes
    ├── api.js              # Tous les fetch centralisés
    ├── auth.js             # Token JWT, session
    ├── ui.js               # Menu, modales (dont showConfirm), navigation
    ├── scan.js             # Logique du scanner
    ├── dashboard.js        # Orchestrateur (40 lignes : nav + init)
    ├── dashboard-overview.js  # KPIs, graphique, historique, benchmark, modale rapport
    ├── dashboard-assets.js    # Inventaire, fréquence, vérification
    └── main.js             # Point d'entrée (détection de page)
```

### Architecture Backend

```
cerberus-scanner/
├── main.py                 # FastAPI + lifespan (scheduler) + routes
├── auth.py                 # JWT, bcrypt, get_current_user
├── database.py             # SQLite : scans, trial, schedules, assets
├── scanner.py              # Nmap + Nuclei + Groq (Semaphore + UA)
├── scheduler.py            # APScheduler : lecture BDD + scan auto
└── .env                    # Secrets (GROQ_API_KEY, etc.)
```

---

## ✅ Ce qui est fonctionnel

### 🎨 Frontend & Design
- [x] Landing Page avec Hero 3D mockup et section Tarifs
- [x] Menu hamburger plein écran (inspiration Discord)
- [x] Modales : Connexion / Inscription / **Confirmation** / **Vérification** / Rapport
- [x] Architecture multi-pages (index / console / dashboard)
- [x] Modularisation JS (9 modules indépendants)

### 🔍 Le Scanner (Console)
- [x] Lancement du scan via l'interface
- [x] **Score de Sécurité** (Rouge/Orange/Vert dynamique)
- [x] **Synthèse pour la Direction** (résumé exécutif)
- [x] **Actions Prioritaires** (floutées si non-Pro 🔒)
- [x] **Détails Techniques** (accordéon, flouté si non-Pro 🔒)

### 🔐 Tunnel de Vente & Auth (Freemium)
- [x] Essai gratuit **sans compte** (1 scan, blocage IP + localStorage)
- [x] Inscription / Connexion avec JWT
- [x] Système de rôles (Gratuit / Pro)
- [x] Limite de 3 scans pour les comptes gratuits
- [x] Blocage des fonctionnalités Pro (blur + cadenas)

### 📊 Le Dashboard (Espace Client)
- [x] Sidebar : Vue d'ensemble / Mes Sites / Historique / Paramètres
- [x] **KPIs** : Score Actuel, Total Scans, Plan
- [x] **Moyenne des PME** : comparatif affiché sous le score, avec explication au clic (calculé sur l'ensemble des scans anonymisés)
- [x] **Graphique d'évolution** (Chart.js)
- [x] **Historique des scans** (liste + modale de rapport)
- [x] **Inventaire "Mes Sites"** : ajout / suppression de sites
- [x] **Score automatique** : dernier score remonté dans la liste
- [x] **Fréquence par site** : Désactivé / Journalier / Hebdo / Mensuel (Pro uniquement)
- [x] **Modale de confirmation** au changement de fréquence

### 🔐 Vérification de Propriété (Légal)
- [x] Code de vérification généré par site (`cerbervs-verify-<hex>`)
- [x] Badge "✓ VÉRIFIÉ" / "⚠️ NON VÉRIFIÉ"
- [x] **Modale d'instructions** : créer `cerbervs.txt` à la racine du site
- [x] Bouton "Copier le code" (presse-papiers)
- [x] Route `POST /assets/{id}/verify` (fetch du fichier côté serveur)
- [x] **Le scheduler ne scanne que les sites vérifiés**

### 🤖 Le Scheduler (Scan Automatique)
- [x] APScheduler lancé au démarrage (lifespan FastAPI)
- [x] Lecture BDD à chaque cycle
- [x] Logique "dû ou pas" selon la fréquence par asset
- [x] Sauvegarde automatique des scans
- [x] **Semaphore(3)** : max 3 scans concurrents
- [x] **User-Agent Cerbervs/1.0** pour ne pas être bloqué par les WAF

---

## 🗺️ Roadmap

### 🥇 Prochaine étape : Alertes Discord Intelligentes

**Architecture Event-Driven :**
- [ ] Table `alerts` (user_email, target, type, severity, message, status)
- [ ] Le scheduler **écrit** dans `alerts` (ne notifie pas directement)
- [ ] Un **worker séparé** lit et dispatche
- [ ] **Routage par sévérité** :
  - 🚨 Critique (score < 40, nouvelle CVE) → Discord immédiat
  - 🟠 Avertissement (baisse 15+ pts) → Discord
  - 🟢 Résolution (faille corrigée) → Discord
- [ ] **Groupement** : 5 failles d'un coup = 1 seul message
- [ ] **Anti-fatigue** : pas de re-alerte si rien ne change

**Canaux :**
1. **Discord** (rapide, gratuit, pour tester la logique)
2. **Email** (Resend/Brevo — SMTP transactionnel)
3. **Slack** (PME françaises)
4. **SMS** (Twilio — plus tard)

### 🥈 Leviers de rétention

- [ ] **Rapport PDF daté et signé**
- [ ] **Webhook sortant générique**
- [ ] **Inversion du blurring** : montrer tous les problèmes en gratuit, bloquer les solutions (recommandé par le persona PME)

### 🔮 Avant déploiement

- [ ] **Migration Postgres** (Neon/Supabase)
- [ ] **Intégration Stripe** (99€/mois réel)
- [ ] **Déploiement staging** (Vercel + Render)
- [ ] **Module Conformité RGPD / ISO 27001**
- [ ] **Chiffrement au repos** des données clients
- [ ] **Vérification DNS TXT** (alternative au fichier `cerbervs.txt`)

---

## 🛠️ Comment reprendre le projet

### 1. Relancer l'environnement

**Terminal 1 (API)** :
```bash
cd ~/Developer/cerberus-scanner
source .venv/bin/activate
uvicorn main:app --reload
```

**Terminal 2 (Frontend)** :
```bash
cd ~/Developer/cerberus-scanner/landing
python3 -m http.server 5500
```

### 2. Accès

- 🌐 **Landing** : http://localhost:5500/index.html
- 🚀 **Console** : http://localhost:5500/console.html
- 📊 **Dashboard** : http://localhost:5500/dashboard.html
- 📚 **API Docs** : http://localhost:8000/docs

### 3. Compte de test

- **Email** : `test@test.com`
- **Mot de passe** : `azerty`

**Basculer Pro ↔ Gratuit** :
```bash
# Passer en Pro
sqlite3 users.db "UPDATE users SET is_pro = 1 WHERE email = 'test@test.com';"

# Repasser en Gratuit
sqlite3 users.db "UPDATE users SET is_pro = 0 WHERE email = 'test@test.com';"
```
*(Rafraîchis la page après chaque bascule pour recharger `is_pro` via `/auth/me`.)*

---

## 📚 Documentation complémentaire

- `DEBUG_LANGFUSE.md` — Journal de résolution des problèmes Langfuse (projet MLOps initial)

---

## 👤 Auteur

**Payet** — Projet réalisé dans le cadre d'une formation Ingénieur Security (2025-2026)

- 🐙 GitHub : [@PayetDm](https://github.com/payetdm)

## 📄 Licence

Ce projet est sous licence **MIT**. Voir le fichier [LICENSE](./LICENSE) pour plus de détails.

---

**Dernière mise à jour** : Décembre 2026 — Vérification de propriété + Moyenne des PME (benchmark) + Refactor modulaire.

---

### 📝 Ce qui a changé dans cette version

| Avant | Après |
|---|---|
| "Benchmark concurrentiel" dans roadmap | **"Moyenne des PME"** dans "Ce qui est fonctionnel" |
| `dashboard-overview.js` = KPIs + graphique | `dashboard-overview.js` = KPIs + graphique + **benchmark** |
| Pas de mention du tooltip benchmark | Ajout de la description "explication au clic" |

---