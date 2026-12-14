# 🐕 Cerbervs — Plateforme de Sécurité Nouvelle Génération

> **La plateforme de sécurité qui comprend votre infrastructure, corrige vos failles, prouve votre conformité et anticipe les menaces.**

Cerbervs n'est pas un simple scanner de vulnérabilités. C'est un **partenaire de sécurité** conçu pour les PME françaises et européennes qui n'ont pas de DSI dédiée.

![Python](https://img.shields.io/badge/Python-3.15-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)
![Groq](https://img.shields.io/badge/Groq-Llama%203.3%2070B-orange)
![Nmap](https://img.shields.io/badge/Nmap-7.993-green)
![Nuclei](https://img.shields.io/badge/Nuclei-latest-red)
![Security](https://img.shields.io/badge/Security-JWT%20%7C%20RBAC-red)
![Status](https://img.shields.io/badge/Status-MVP%20en%20cours-yellow)

---

## 🎯 Vision du Produit

**Positionnement** : SaaS Premium à **99 €/mois** (pas 49 €).
Le prix n'est pas le problème, c'est la profondeur de la promesse : détection **+ correction + conformité + alertes intelligentes**.

**Cible** : PME françaises et européennes, sans DSI interne, sensibles au RGPD, à la CNIL et à la doctrine ANSSI.

---

## 🏗️ Architecture Technique

### Stack
| Domaine | Technologie |
|---|---|
| **Backend** | FastAPI (Python 3.15), SQLite (migration Postgres prévue avant déploiement) |
| **Frontend** | HTML/CSS/JS natif (modulaire, ES6 modules), design "Dark Liquid Glass" |
| **Moteur de Scan** | Nmap (ports/services/versions) + Nuclei (vulnérabilités web) |
| **Intelligence Artificielle** | Groq (Llama 3.3 70B) pour l'analyse et la rédaction des rapports |
| **Scheduler** | APScheduler (BackgroundScheduler) |
| **Sécurité** | JWT (python-jose), Hashage bcrypt (passlib), limitation par IP |

### Architecture Frontend (modulaire)

```
landing/
├── index.html              # Landing Page (Hero, Features, Tarifs, Footer)
├── console.html            # Console de scan (page dédiée)
├── dashboard.html          # Espace client (page dédiée)
├── style.css               # Design "Dark Liquid Glass" global
├── logo.png                # Logo Cerbervs
└── js/
    ├── config.js           # API_URL, constantes
    ├── api.js              # Tous les fetch centralisés
    ├── auth.js             # Token JWT, session
    ├── ui.js               # Menu, modales, navigation
    ├── scan.js             # Logique du scanner
    ├── dashboard.js        # KPIs, graphique, inventaire, fréquence
    └── main.js             # Point d'entrée (détection de page)
```

### Architecture Backend

```
cerberus-scanner/
├── main.py                 # App FastAPI + lifespan (scheduler) + toutes les routes
├── auth.py                 # JWT, hashage bcrypt, get_current_user
├── database.py             # SQLite : scans, users, trial, schedules, assets
├── scanner.py              # Nmap, Nuclei, Groq (avec Semaphore + User-Agent)
├── scheduler.py            # APScheduler : lecture assets + scan auto
└── .env                    # Secrets (GROQ_API_KEY, etc.)
```

---

## ✅ Ce qui est fonctionnel

### 🎨 Frontend & Design
- [x] Landing Page avec Hero 3D mockup et section Tarifs
- [x] Menu hamburger plein écran (inspiration Discord)
- [x] Modales de Connexion / Inscription
- [x] Architecture multi-pages (index / console / dashboard)
- [x] Modularisation JS (7 modules indépendants)
- [x] **Modale de confirmation** (changement de fréquence) + modale de succès

### 🔍 Le Scanner (Console)
- [x] Lancement du scan via l'interface
- [x] Affichage du **Score de Sécurité** (Rouge/Orange/Vert dynamique)
- [x] **Synthèse pour la Direction** (résumé exécutif)
- [x] **Actions Prioritaires** (bloquées par flou Premium 🔒)
- [x] **Détails Techniques** (accordéon, bloqué par flou Premium 🔒)

### 🔐 Tunnel de Vente & Auth (Freemium)
- [x] Essai gratuit **sans compte** (1 scan, blocage IP + localStorage)
- [x] Inscription / Connexion avec JWT
- [x] Système de rôles (Gratuit / Pro)
- [x] Limite de 3 scans pour les comptes gratuits
- [x] Blocage des fonctionnalités Pro (blur + cadenas)

### 📊 Le Dashboard (Espace Client)
- [x] Sidebar de navigation (Vue d'ensemble / Mes Sites / Scan Auto / Historique / Paramètres)
- [x] **KPIs** : Score Actuel, Total Scans, Plan
- [x] **Graphique d'évolution** (Chart.js)
- [x] **Historique des scans** (liste + modale de rapport)
- [x] **Inventaire "Mes Sites"** : ajout/suppression de sites
- [x] **Score automatique** : le dernier score de chaque site remonte dans la liste
- [x] **Fréquence par site** : Désactivé / Journalier / Hebdomadaire / Mensuel
- [x] **Modale de confirmation** au changement de fréquence

### 🤖 Le Scheduler (Scan Automatique)
- [x] **APScheduler** lancé au démarrage (lifespan FastAPI)
- [x] Lecture de la BDD **à chaque cycle** (pas juste au boot)
- [x] **Logique "dû ou pas"** selon la fréquence de chaque asset
- [x] **Sauvegarde automatique** des scans (le dashboard se met à jour seul)
- [x] **Sécurité** : Semaphore(3) max 3 scans concurrents
- [x] **User-Agent identifié** (`Cerbervs/1.0`) pour ne pas être bloqué par les WAF

---

## 🚧 Ce qui est en cours

Rien en cours de code. Le **dernier bug** (modale de confirmation) a été réglé ce matin. ✅

---

## 🗺️ La Roadmap (révisée après conseils CTO)

### 🥇 Prochaine étape : Vérification de propriété (LÉGAL — prioritaire)

**Pourquoi maintenant ?** Aujourd'hui, un utilisateur peut scanner n'importe quel domaine (illégal). De plus, le blocage par IP est trivialement contournable (VPN).

**Solution à implémenter :**
- [ ] Colonne `verified` (BOOLEAN) + `verification_code` dans la table `assets`
- [ ] Génération d'un code unique par site (ex: `cerbervs-verify-abc123`)
- [ ] Le client crée un fichier `.txt` à la racine de son site (ou un enregistrement DNS TXT)
- [ ] Route `POST /assets/{id}/verify` qui check le fichier
- [ ] Le scheduler ne scanne **que** les sites `verified`

### 🥈 Étape suivante : Alertes Intelligentes (Anti-Fatigue)

**Architecture Event-Driven (validée) :**
- [ ] Table `alerts` (user_email, target, type, severity, message, status)
- [ ] Le scheduler **écrit** dans `alerts` (ne notifie pas directement)
- [ ] Un **worker séparé** (APScheduler toutes les minutes) lit et dispatche
- [ ] **Routage par sévérité** :
  - 🚨 Critique (score < 40, nouvelle CVE) → Email + Discord
  - 🟠 Avertissement (baisse de 15+ pts) → Discord
  - 🟢 Résolution (faille corrigée) → Discord + Email
- [ ] **Groupement** : 5 failles d'un coup = 1 seul message
- [ ] **Retry avec backoff** + journalisation

**Canaux (ordre d'implémentation)** :
1. Discord (rapide, gratuit, pour tester la logique)
2. Email (Resend/Brevo — SMTP transactionnel, quelques €/mois)
3. Slack (PME françaises — dès les premiers clients)
4. SMS (Twilio — seulement si des clients le payent)

### 🥉 Ensuite : Les leviers de rétention

- [ ] **Benchmark concurrentiel** ("Votre score 62 / Moyenne PME 78 / Top 30%") — facile à coder avec un `AVG(score)`
- [ ] **Rapport PDF daté et signé** (valeur perçue immédiate pour un comité de direction ou un assureur cyber)
- [ ] **Webhook sortant générique** (pour les clients avancés / SIEM)

### 🔮 Plus tard (avant déploiement)

- [ ] **Migration Postgres** (Neon/Supabase — gratuit au démarrage)
- [ ] **Intégration Stripe** (99€/mois réel)
- [ ] **Déploiement staging** (Vercel + Render)
- [ ] **Conformité RGPD / ISO 27001** (module dédié)
- [ ] **Chiffrement au repos** des données clients
- [ ] **Politique de rétention** explicite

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

### 3. Test de validation (30 secondes)

1. Se connecter sur `dashboard.html`
2. Aller dans **"🌐 Mes Sites"**
3. Ajouter un site (ex: `scanme.nmap.org`)
4. Attendre le prochain cycle du scheduler (ou modifier `hours=1` → `minutes=1` dans `scheduler.py` pour tester)
5. Le score doit se mettre à jour tout seul !

---

## 🔬 Tests unitaires (à venir)

Pour l'instant, les tests sont manuels. La vérification viendra après le déploiement.

---

## 📚 Documentation complémentaire

- `DEBUG_LANGFUSE.md` — Journal de résolution des problèmes Langfuse (projet MLOps initial)

---

## 👤 Auteur

**Payet** — Projet réalisé dans le cadre d'une formation MLOps (2025-2026)

- 🐙 GitHub : [@PayetDm](https://github.com/payetdm)

## 📄 Licence

Ce projet est sous licence **MIT**. Voir le fichier [LICENSE](./LICENSE) pour plus de détails.

---

**Dernière mise à jour** : Décembre 2026 — Session de développement intense (Scheduler + Modales + Refactor multi-pages).

---

### 📝 Notes pour la prochaine session

**Ce qui a été validé aujourd'hui :**
- ✅ Fix du bug "Ajouter un site" (le bouton fonctionne)
- ✅ Fix du bug modale `confirmModal` (le changement de fréquence affiche bien la confirmation)
- ✅ Le scheduler APScheduler tourne et scanne automatiquement les sites
- ✅ Correction de l'indexation des colonnes dans `GET /assets`

**Prochaine session — Ordre recommandé :**
1. **Vérification de propriété** (obligatoire avant déploiement — légal)
2. **Alertes Discord intelligentes** (avec la logique anti-fatigue)
3. **Benchmark concurrentiel** (facile, très vendeur)
4. **Rapport PDF**

**Débat en cours à trancher :**
- On a évoqué la migration Postgres (SQLite va bloquer en prod multi-clients) mais c'est **OK pour MVP en SQLite**, on migre juste avant déploiement.
- Le pricing est fixé à **99 €/mois** pour le plan Pro (pas 49 €).

---