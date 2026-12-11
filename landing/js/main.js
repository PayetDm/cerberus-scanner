import { api } from './api.js';
import { isLoggedIn, setSession, clearSession } from './auth.js';
import { initUI, updateLoggedInUI, resetLoggedOutUI, isRegistering } from './ui.js';
import { initScan, setProStatus as setScanPro } from './scan.js';
import { initDashboard, setProStatus as setDashPro } from './dashboard.js';

let isPro = false;

document.addEventListener('DOMContentLoaded', async () => {
    // 1. Init UI (navbar, menu, modales - toujours utiles)
    initUI();

    // 2. Détecter la page actuelle
    const currentPage = window.location.pathname.split('/').pop() || 'index.html';

    // 3. Init spécifique selon la page
    if (currentPage === 'console.html') {
        initScan();
    }
    if (currentPage === 'dashboard.html') {
        initDashboard();
    }

    // 4. Form d'authentification (existe sur toutes les pages via les modales)
    const authForm = document.getElementById('authForm');
    if (authForm) {
        authForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const email = document.getElementById('emailInput').value;
            const password = document.getElementById('passwordInput').value;
            const isRegister = isRegistering();

            try {
                const data = isRegister
                    ? await api.register(email, password)
                    : await api.login(email, password);

                setSession(data.access_token, email);
                window.location.reload();
            } catch (error) {
                alert("Erreur : " + error.message);
            }
        });
    }

    // 5. Bouton Upgrade (uniquement sur index.html)
    const upgradeBtn = document.getElementById('upgradeBtn');
    if (upgradeBtn) {
        upgradeBtn.addEventListener('click', async () => {
            if (!isLoggedIn()) {
                alert("Connectez-vous d'abord.");
                return;
            }
            try {
                await api.upgrade();
                alert("🎉 Félicitations, vous êtes maintenant Pro ! Déconnectez-vous et reconnectez-vous.");
                clearSession();
                window.location.reload();
            } catch (error) {
                alert("Erreur : " + error.message);
            }
        });
    }

    // 6. Vérifier le statut Pro au démarrage
    if (isLoggedIn()) {
        updateLoggedInUI();
        try {
            const user = await api.me();
            isPro = user.is_pro;
            
            // Propager le statut Pro aux modules concernés (s'ils sont chargés)
            if (currentPage === 'console.html') setScanPro(isPro);
            if (currentPage === 'dashboard.html') setDashPro(isPro);
            
            applyProUI(isPro);
        } catch (e) {
            console.log("Session expirée, on nettoie.");
            clearSession();
            window.location.reload();
        }
    } else {
        resetLoggedOutUI();
        applyProUI(false);
    }
});

function applyProUI(pro) {
    const premiumBlur = document.getElementById('premiumBlur');
    const actionsBlur = document.getElementById('actionsBlur');
    
    if (premiumBlur) premiumBlur.style.display = pro ? 'none' : 'flex';
    if (actionsBlur) actionsBlur.style.display = pro ? 'none' : 'flex';
}