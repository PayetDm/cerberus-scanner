import { isLoggedIn, clearSession } from './auth.js';

// Éléments DOM
const elements = {};

export function initUI() {
    // Cache les éléments
    elements.fullscreenMenu = document.getElementById('fullscreenMenu');
    elements.consoleSection = document.getElementById('console');
    elements.dashboardSection = document.getElementById('dashboardSection');
    elements.pricingSection = document.getElementById('pricingSection');
    elements.authModal = document.getElementById('authModal');
    elements.reportModal = document.getElementById('reportModal');

    // --- Menu hamburger ---
    document.getElementById('menuBtn').addEventListener('click', () => {
        elements.fullscreenMenu.classList.add('show');
    });
    document.getElementById('closeMenuBtn').addEventListener('click', () => {
        elements.fullscreenMenu.classList.remove('show');
    });

    // --- Navigation ---
    document.getElementById('navScanBtn').addEventListener('click', (e) => {
        e.preventDefault();
        showPage('console');
    });

    document.getElementById('navPricingBtn').addEventListener('click', (e) => {
        e.preventDefault();
        showPage('pricing');
    });

    // Note : navHistoryBtn est géré dans dashboard.js (car il charge des données)

    // --- Modale de connexion ---
    document.getElementById('openLoginBtn').addEventListener('click', () => openAuthModal(false));
    document.getElementById('openLoginBtn2').addEventListener('click', () => openAuthModal(false));
    document.getElementById('closeModalBtn').addEventListener('click', () => {
        elements.authModal.style.display = 'none';
    });

    // --- Modale de rapport ---
    document.getElementById('closeReportModalBtn').addEventListener('click', () => {
        elements.reportModal.style.display = 'none';
    });

    // --- Fermeture au clic extérieur ---
    window.addEventListener('click', (e) => {
        if (e.target === elements.authModal) elements.authModal.style.display = 'none';
        if (e.target === elements.reportModal) elements.reportModal.style.display = 'none';
    });

    // --- Boutons de retour au site ---
    document.getElementById('backToSiteBtn')?.addEventListener('click', () => showPage('console'));

    // --- Update UI si déjà connecté ---
    if (isLoggedIn()) {
        updateLoggedInUI();
    }
}

// Navigation entre les pages (console / pricing / dashboard)
export function showPage(page) {
    elements.consoleSection.style.display = 'none';
    elements.pricingSection.style.display = 'none';
    elements.dashboardSection.style.display = 'none';

    if (page === 'console') elements.consoleSection.style.display = 'flex';
    if (page === 'pricing') elements.pricingSection.style.display = 'flex';
    if (page === 'dashboard') elements.dashboardSection.style.display = 'block';

    elements.fullscreenMenu.classList.remove('show');
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Gestion de la modale d'authentification
let isRegisterMode = false;

export function openAuthModal(register = false) {
    isRegisterMode = register;
    updateAuthModalUI();
    elements.authModal.style.display = 'flex';
    elements.fullscreenMenu.classList.remove('show');
}

function updateAuthModalUI() {
    document.getElementById('modalTitle').innerText = isRegisterMode ? "Créer un compte" : "Connexion";
    document.getElementById('submitAuthBtn').innerText = isRegisterMode ? "S'inscrire" : "Entrer";
    document.getElementById('toggleAuthText').innerText = isRegisterMode ? "Déjà un compte ?" : "Pas encore de compte ?";
    document.getElementById('toggleAuthLink').innerText = isRegisterMode ? "Se connecter" : "S'inscrire";
}

export function isRegistering() {
    return isRegisterMode;
}

// Mise à jour UI quand connecté
export function updateLoggedInUI() {
    const btn1 = document.getElementById('openLoginBtn');
    const btn2 = document.getElementById('openLoginBtn2');
    
    btn1.innerText = "Déconnexion";
    btn1.onclick = () => { clearSession(); window.location.reload(); };
    btn2.innerText = "Déconnexion";
    btn2.onclick = () => { clearSession(); window.location.reload(); };
}

// Toggle entre login et register
document.addEventListener('DOMContentLoaded', () => {
    const toggleLink = document.getElementById('toggleAuthLink');
    if (toggleLink) {
        toggleLink.addEventListener('click', (e) => {
            e.preventDefault();
            isRegisterMode = !isRegisterMode;
            updateAuthModalUI();
        });
    }
});

// Reset UI si déconnecté
export function resetLoggedOutUI() {
    const btn1 = document.getElementById('openLoginBtn');
    const btn2 = document.getElementById('openLoginBtn2');
    btn1.innerText = "Connexion";
    btn1.onclick = () => openAuthModal(false);
    btn2.innerText = "Connexion";
    btn2.onclick = () => openAuthModal(false);
}