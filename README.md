# 🐕 Projet Cerbervs — État des lieux & Roadmap

## 🎯 Vision du Produit
Cerbervs n'est pas un simple scanner de vulnérabilités. C'est une **plateforme de sécurité** (SaaS) qui comprend l'infrastructure du client, corrige ses failles, prouve sa conformité (RGPD/ISO) et anticipe les menaces.

---

## 🏗️ Architecture Technique
- **Backend** : FastAPI (Python), SQLite (Bases de données `users.db` et `cerberus_history.db`).
- **Frontend** : HTML/CSS/JS natif (modulaire), design "Dark Liquid Glass" (inspiration Discord).
- **Moteur de Scan** : Nmap (ports/services) + Nuclei (vulnérabilités web).
- **Intelligence Artificielle** : Groq (Llama 3.3 70B) pour l'analyse et la rédaction des rapports.
- **Sécurité** : JWT (Tokens), Hashage bcrypt, limitation des scans gratuits par IP.

---

## ✅ Ce qu'on a déjà fait (Fonctionnel)

### 1. Interface & Design (Frontend)
- [x] Landing Page (Index) : Hero, présentation, section Tarifs, Footer géant.
- [x] Menu Hamburger fonctionnel avec effet "Glass".
- [x] Modales de Connexion / Inscription.
- [x] Séparation en 3 pages distinctes (`index.html`, `console.html`, `dashboard.html`).
- [x] Architecture JavaScript modulaire (`api.js`, `auth.js`, `ui.js`, `scan.js`, `dashboard.js`, `main.js`).

### 2. Le Scanner (Console)
- [x] Lancement du scan via l'interface.
- [x] Affichage du **Score de Sécurité** (couleur dynamique Rouge/Orange/Vert).
- [x] Affichage de la **Synthèse pour la Direction**.
- [x] Affichage des **Actions Prioritaires** (bloquées par un flou Premium).
- [x] Menu déroulant pour les **Détails Techniques** (bloqué par un flou Premium).

### 3. Le Tunnel de Vente & Authentification (Freemium)
- [x] Essai gratuit **sans compte** (1 scan, blocage par IP + localStorage).
- [x] Inscription / Connexion avec JWT.
- [x] Système de rôles (Gratuit vs Pro).
- [x] Limite de 3 scans pour les comptes gratuits.
- [x] Blocage des fonctionnalités Pro (blur + cadenas).

### 4. Le Dashboard (Espace Client)
- [x] Sidebar de navigation (Vue d'ensemble, Scan Auto, Historique, Paramètres).
- [x] KPIs en haut (Score Actuel, Total Scans, Plan Actuel).
- [x] Graphique d'évolution du score (Chart.js).
- [x] Historique des scans sous forme de liste.
- [x] Onglet **"Mes Sites" (Inventaire)** : Le client peut ajouter des sites (ex: `monsite.com`). La liste récupère automatiquement le dernier score du site.

---

## 🚧 Ce qui est en cours (Le petit bug à fixer)
- [ ] **Le bouton "Ajouter un site"** dans l'onglet "Mes Sites" ne réagit pas. (À vérifier dans la console : soit l'ID `addAssetBtn` manque dans le HTML, soit `initAssets()` n'est pas appelé dans `dashboard.js`).

---

## 🗺️ La Roadmap (Ce qu'on a prévu)

### Étape 1 : Finaliser l'Inventaire (Prochaine session)
- Corriger le bouton "Ajouter un site".
- Faire en sorte que quand on clique sur un site dans l'inventaire, ça lance un scan direct ou ça affiche son dernier rapport.

### Étape 2 : Le Scan Automatique (La vraie valeur Premium)
- [ ] Mettre en place un **Scheduler** (APScheduler) dans FastAPI.
- [ ] Le serveur scanne automatiquement les sites de l'inventaire selon la fréquence choisie (Journalier / Hebdo / Mensuel).
- [ ] Générer une "Baseline" (état de référence) pour ne pas alerter pour rien.

### Étape 3 : Les Alertes Intelligentes (Éviter la Fatigue d'Alerte)
- [ ] Configurer un Webhook Discord pour les clients Pro.
- [ ] **Logique** : Alerter **uniquement** si une nouvelle faille critique apparaît ou si le score chute de plus de 15 points. Pas de spam.

### Étape 4 : Rapports & Conformité (Le nerf de la guerre)
- [ ] Bouton "Télécharger le rapport PDF" (signé, daté).
- [ ] Module de conformité RGPD / ISO 27001 (ex: "Vous validez 7 contrôles sur 10").

### Étape 5 : Business & Déploiement
- [ ] Intégration **Stripe** (paiement réel de l'abonnement à 99€/mois).
- [ ] Déploiement en ligne (Vercel pour le front, Render pour l'API).

---

## 🚀 Comment reprendre la prochaine fois ?

1. Ouvre **2 terminaux** dans VS Code.
2. **Terminal 1 (API)** :
   ```bash
   cd cerberus-scanner
   source .venv/bin/activate
   uvicorn main:app --reload
   ```
3. **Terminal 2 (Frontend)** :
   ```bash
   cd cerberus-scanner/landing
   python3 -m http.server 5500
   ```
4. Va sur `http://localhost:5500/dashboard.html`.
5. Ouvre la console (F12) et dis-moi ce que dit l'erreur quand tu cliques sur "Ajouter le site".

---