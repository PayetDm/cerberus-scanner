import { api } from './api.js';
import { isLoggedIn, hasUsedTrial, markTrialUsed } from './auth.js';
import { openAuthModal, showPage } from './ui.js';

let isPro = false;

export function setProStatus(status) {
    isPro = status;
}

export function initScan() {
    const check = document.getElementById('authCheck');
    const btn = document.getElementById('scanBtn');
    const toggleTech = document.getElementById('toggleTech');
    const techDetails = document.getElementById('techDetails');
    const arrowIcon = document.getElementById('arrowIcon');

    // 🛡️ Sécurité : si on n'est pas sur la console, on ne fait rien
    if (!check || !btn || !toggleTech) return;

    // Accordéon détails techniques
    toggleTech.addEventListener('click', () => {
        const isHidden = techDetails.style.display === 'none';
        techDetails.style.display = isHidden ? 'block' : 'none';
        arrowIcon.style.transform = isHidden ? 'rotate(180deg)' : 'rotate(0deg)';
    });

    // Activation du bouton scan via checkbox
    check.addEventListener('change', () => {
        btn.disabled = !check.checked;
        btn.style.opacity = check.checked ? '1' : '0.5';
    });

    // Lancer le scan
    btn.addEventListener('click', async () => {
        const target = document.getElementById('targetInput').value;

        // Vérification locale pour les invités
        if (!isLoggedIn() && hasUsedTrial()) {
            alert("Vous avez déjà utilisé votre essai gratuit. Veuillez créer un compte pour continuer.");
            openAuthModal(false);
            return;
        }

        btn.disabled = true;
        btn.innerHTML = "⏳ Scan en cours...";
        document.getElementById('resultsArea').style.display = 'none';

        try {
            const data = await api.scan(target);
            displayScanResult(data);

            // Marquer l'essai utilisé pour les invités
            if (!isLoggedIn()) markTrialUsed();

                } catch (error) {
            if (error.status === 403) {
                // 🆕 Modale au lieu de l'alert
                const modal = document.getElementById('limitModal');
                const msgEl = document.getElementById('limitMessage');
                const titleEl = document.getElementById('limitTitle');
                
                if (modal && msgEl) {
                    if (error.message.includes("essai gratuit")) {
                        titleEl.innerText = "Essai gratuit utilisé";
                        msgEl.innerText = error.message;
                        markTrialUsed();
                    } else {
                        titleEl.innerText = "Limite gratuite atteinte";
                        msgEl.innerText = "Vous avez utilisé vos 3 scans gratuits ce mois-ci. Ils se rechargeront automatiquement dans 30 jours. Passez à Pro pour scanner sans limite et débloquer toutes les fonctionnalités dès maintenant.";
                    }
                    modal.style.display = 'flex';
                } else {
                    alert(error.message);
                }
                return;
            }
            alert("Erreur : " + error.message);
        } finally {
            btn.innerHTML = "🚀 Lancer le Scan";
            btn.disabled = false;
            check.dispatchEvent(new Event('change'));
        }
    });

        // 🆕 Fermeture de la modale limite
    const limitModal = document.getElementById('limitModal');
    if (limitModal) {
        document.getElementById('closeLimitModalBtn')?.addEventListener('click', () => limitModal.style.display = 'none');
        document.getElementById('limitCancelBtn')?.addEventListener('click', () => limitModal.style.display = 'none');
        window.addEventListener('click', (e) => {
            if (e.target === limitModal) limitModal.style.display = 'none';
        });
    }
}

// Affichage des résultats du scan
function displayScanResult(data) {
    const report = data.report;
    console.log("📄 RAPPORT BRUT :", report); // 🆕 pour debug

    const scoreMatch = report.match(/\[SCORE\]\s*:?\s*([\s\S]*?)(?=\[[A-Z_]+\]|$)/);
    const summaryMatch = report.match(/\[RESUME\]\s*:?\s*([\s\S]*?)(?=\[[A-Z_]+\]|$)/);
    const problemsMatch = report.match(/\[PROBLEMES\]\s*:?\s*([\s\S]*?)(?=\[[A-Z_]+\]|$)/);
    const actionsMatch = report.match(/\[ACTIONS_PRIORITAIRES\]\s*:?\s*([\s\S]*?)(?=\[[A-Z_]+\]|$)/);
    const detailsMatch = report.match(/\[DETAILS_TECHNIQUES\]\s*:?\s*([\s\S]*)/);

    let score = 50;
    if (scoreMatch) {
        const num = parseInt(scoreMatch[1].match(/\d+/));
        if (!isNaN(num)) score = num;
    }

    const scoreEl = document.getElementById('scoreValue');
    if (scoreEl) {
        scoreEl.innerText = score;
        scoreEl.style.color = score < 50 ? "#ff4b4b" : (score < 80 ? "#faa61a" : "#27c93f");
    }

    const summaryEl = document.getElementById('summaryText');
    if (summaryEl && summaryMatch) summaryEl.innerText = summaryMatch[1].trim();

    const problemsEl = document.getElementById('problemsText');
    if (problemsEl && problemsMatch) problemsEl.innerHTML = marked.parse(problemsMatch[1].trim());

    const actionsEl = document.getElementById('actionsText');
    if (actionsEl && actionsMatch) actionsEl.innerHTML = marked.parse(actionsMatch[1].trim());

    const reportEl = document.getElementById('reportContent');
    if (reportEl && detailsMatch) reportEl.innerHTML = marked.parse(detailsMatch[1].trim());

    // Affichage des zones floutées pour les utilisateurs gratuits
    const actionsBlur = document.getElementById('actionsBlur');
    const premiumBlur = document.getElementById('premiumBlur');
    if (actionsBlur) actionsBlur.style.display = isPro ? 'none' : 'flex';
    if (premiumBlur) premiumBlur.style.display = isPro ? 'none' : 'flex';

    const resultsArea = document.getElementById('resultsArea');
    if (resultsArea) resultsArea.style.display = 'block';
}