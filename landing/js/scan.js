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
                alert(error.message);
                if (error.message.includes("essai gratuit")) markTrialUsed();
                showPage('pricing');
                return;
            }
            alert("Erreur : " + error.message);
        } finally {
            btn.innerHTML = "🚀 Lancer le Scan";
            check.dispatchEvent(new Event('change'));
        }
    });
}

function displayScanResult(data) {
    const report = data.report;
    const scoreMatch = report.match(/\[SCORE\]\s*([\s\S]*?)(?=\[|$)/);
    const summaryMatch = report.match(/\[RESUME\]\s*([\s\S]*?)(?=\[|$)/);
    const actionsMatch = report.match(/\[ACTIONS_PRIORITAIRES\]\s*([\s\S]*?)(?=\[|$)/);
    const detailsMatch = report.match(/\[DETAILS_TECHNIQUES\]\s*([\s\S]*)/);

    let score = 50;
    if (scoreMatch) {
        const num = parseInt(scoreMatch[1].match(/\d+/));
        if (!isNaN(num)) score = num;
    }

    const scoreEl = document.getElementById('scoreValue');
    scoreEl.innerText = score;
    scoreEl.style.color = score < 50 ? "#ff4b4b" : (score < 80 ? "#faa61a" : "#27c93f");

    if (summaryMatch) document.getElementById('summaryText').innerText = summaryMatch[1].trim();
    if (actionsMatch) document.getElementById('actionsText').innerHTML = marked.parse(actionsMatch[1].trim());
    if (detailsMatch) document.getElementById('reportContent').innerHTML = marked.parse(detailsMatch[1].trim());

    // Gestion du flou Premium
    const actionsBlur = document.getElementById('actionsBlur');
    const premiumBlur = document.getElementById('premiumBlur');
    actionsBlur.style.display = isPro ? 'none' : 'flex';
    premiumBlur.style.display = isPro ? 'none' : 'flex';

    document.getElementById('resultsArea').style.display = 'block';
}