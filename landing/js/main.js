import { api } from './api.js';
import { isLoggedIn, setSession, clearSession } from './auth.js';
import { initUI, updateLoggedInUI, resetLoggedOutUI, isRegistering } from './ui.js';
import { initScan, setProStatus as setScanPro } from './scan.js';
import { initDashboard, setProStatus as setDashPro } from './dashboard.js';

let isPro = false;

document.addEventListener('DOMContentLoaded', async () => {
    // 1. Init UI et modules
    initUI();
    initScan();
    initDashboard();

    // 2. Form d'authentification
    const authForm = document.getElementById('authForm');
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

    // 3. Bouton Upgrade
    document.getElementById('upgradeBtn').addEventListener('click', async () => {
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

    // 4. Vérifier le statut Pro au démarrage
    if (isLoggedIn()) {
        updateLoggedInUI();
        try {
            const user = await api.me();
            isPro = user.is_pro;
            setScanPro(isPro);
            setDashPro(isPro);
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
    
    if (pro) {
        premiumBlur.style.display = 'none';
        actionsBlur.style.display = 'none';
    } else {
        premiumBlur.style.display = 'flex';
        actionsBlur.style.display = 'flex';
    }
}