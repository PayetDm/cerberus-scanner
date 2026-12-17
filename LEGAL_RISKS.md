# ⚖️ Charte de Conformité & Risques Juridiques

> **AVERTISSEMENT : Ce document est opposable à toute nouvelle feature ou communication marketing. Aucune fonctionnalité ne doit être déployée si elle viole ces règles.**

Ce projet vise les PME françaises et européennes. La conformité légale n'est pas une option, c'est un prérequis technique.

## 1. 🚫 Interdiction Absolue de Certification

*   **NE JAMAIS utiliser le mot "Certifié", "Label" ou "Garanti"** en référence à l'ANSSI, ISO 27001, ou HDS (Hébergement Données de Santé) sauf si le certificat officiel est obtenu.
    *   ❌ **Interdit :** *"Rapport certifié ANSSI"*, *"Conforme ISO 27001"*, *"Garantie de conformité RGPD"*.
    *   ✅ **Autorisé :** *"Structuré selon les recommandations de l'ANSSI"*, *"Outil d'aide à la conformité RGPD"*, *"Respectueux des bonnes pratiques de l'ANSSI"*.
*   **Pourquoi ?** L'ANSSI ne délivre pas de labels pour des outils logiciels simples. Dire le contraire est du **faux et usage de faux** (pénal).
*   **Exception :** Si vous obtenez officiellement le label SecNumCloud, vous pouvez l'afficher. Sinon, restez sur "Outil d'aide".

## 2. 🛡️ Protection des Données (RGPD & CNIL)

*   **Hébergement des données :**
    *   ✅ **Obligatoire :** Toutes les données clients (scans, comptes, chats, rapports) doivent être physiquement hébergées en **Union Européenne** (région `eu-west-3` Paris ou `eu-west-1` Irlande).
    *   ❌ **Interdit :** Stocker les données sur des serveurs US, Asie ou ailleurs sans clause spécifique et anonymisation forte.
*   **IA Externe (Groq/AWS) :**
    *   ❌ **Interdit :** Envoyer les données brutes des clients (URLs, scans, emails, contenus de chat) à un modèle IA hébergé hors UE sans anonymisation préalable.
    *   ✅ **Obligatoire :** Anonymiser les données avant l'appel API ou utiliser un modèle garanti "Zero Retention".
*   **Droit à l'oubli et à la portabilité :**
    *   ✅ **Obligatoire :** Un bouton **"Supprimer mon compte et toutes mes données"** doit être visible et fonctionnel dans les paramètres du dashboard.
    *   ✅ **Obligatoire :** Un bouton **"Exporter mes données"** (format JSON ou CSV) doit être disponible.
    *   ✅ **Délai :** La suppression des données doit être effective sous 30 jours maximum (idéalement immédiatement).

## 3. 📄 Mentions Légales & Transparence

*   **Obligatoire :** Une page `/mentions-legales` doit être accessible depuis le footer de **TOUS** les pages du site.
*   **Contenu minimum des Mentions Légales :**
    *   Identité complète du responsable de publication (Nom, Prénom, Adresse physique, Email).
    *   Identité de l'hébergeur du site (Nom, Adresse physique, Téléphone).
    *   Numéro de SIRET (si applicable).
    *   Numéro de TVA intracommunautaire (si applicable).
*   **Politique de Confidentialité :**
    *   Doit être accessible via un lien clair.
    *   Doit détailler : quelles données sont collectées, pourquoi, combien de temps elles sont gardées, et quels sont les droits des utilisateurs.
*   **Cookies :**
    *   ❌ **Interdit :** Utiliser des cookies de traçage (analytics, publicité) sans consentement préalable.
    *   ✅ **Obligatoire :** Une bannière de consentement doit être présente. Les cookies non essentiels ne doivent pas être activés par défaut.
*   **Langue :**
    *   L'interface destinée aux clients français doit être **entièrement en français** (Loi Toubon).
    *   Les CGV et mentions légales doivent aussi être en français.

## 4. 📝 Responsabilité & CGV (Conditions Générales de Vente)

*   **Clause de non-responsabilité :** Les CGV doivent explicitement exclure la responsabilité de Cerbervs en cas de **"dommages indirects"** (perte de chiffre d'affaires, interruption d'activité, perte de données) liés à l'utilisation des rapports ou de l'outil.
*   **Mode Non-Intrusif :**
    *   ✅ **Obligatoire :** Le scanner doit être par défaut en mode "passif" ou "léger".
    *   ✅ **Obligatoire :** Tout scan "agressif" (qui pourrait faire planter ou ralentir un serveur) doit nécessiter un **accord écrit explicite** du client avant exécution.
*   **Assurance :**
    *   ✅ **Obligatoire :** Souscrire une **Assurance Responsabilité Civile Professionnelle (RCP)** avant le premier paiement client.

## 5. 💰 Fiscalité & Facturation

*   **TVA B2B (Reverse Charge) :**
    *   Pour les clients professionnels européens (B2B), ne pas appliquer la TVA française.
    *   Indiquer sur la facture : *"TVA non applicable, art. 283-2 du CGI"* (ou équivalent local du pays du client).
*   **Facturation :**
    *   Les factures doivent contenir le numéro de TVA intracommunautaire et le SIRET.
    *   Utiliser un outil comme **Stripe Tax** pour gérer automatiquement les taux de TVA par pays.

---

## ✅ Checklist de Lancement Légal

Avant de passer en "Production" ou de lancer le marketing, cochez ces cases :

- [ ] Page `/mentions-legales` créée, remplie et accessible.
- [ ] Page `/politique-confidentialite` créée, remplie et accessible.
- [ ] Bouton "Supprimer mon compte" visible et fonctionnel dans le dashboard.
- [ ] Bouton "Exporter mes données" visible et fonctionnel dans les paramètres.
- [ ] Hébergement de la base de données confirmé en région UE.
- [ ] Traitement des données envoyées à l'IA (Groq) vérifié (anonymisé ou Zero Retention).
- [ ] CGV relues et corrigées (aucun mot "Certifié", "Garanti" ou "Label" interdit).
- [ ] Interface traduite en français.
- [ ] Assurance RCP souscrite.
- [ ] Bannière de consentement aux cookies mise en place.
```