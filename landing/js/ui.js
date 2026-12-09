import { isLoggedIn, clearSession } from './auth.js';

const elements = {};
let isRegisterMode = false;

export function initUI() {
    // Cache les éléments qui existent potentiellement
    elements.fullscreenMenu = document.getElementById('fullscreenMenu');
    elements.authModal = document.getElementById('authModal');
    elements.reportModal = document.getElementById('reportModal');

    // --- Menu hamburger ---
    document.getElementById('menuBtn')?.addEventListener('click', () => {
        elements.fullscreenMenu?.classList.add('show');
    });
    document.getElementById('closeMenuBtn')?.addEventListener('click', () => {
        elements.fullscreenMenu?.classList.remove('show');
    });

    // --- Ferme le menu au clic sur n'importe quel lien du menu ---
    document.querySelectorAll('.menu-link').forEach(link => {
        link.addEventListener('click', () => {
            elements.fullscreenMenu?.classList.remove('show');
        });
    });

    // --- Boutons de connexion ---
    document.getElementById('openLoginBtn')?.addEventListener('click', () => openAuthModal(false));
    document.getElementById('openLoginBtn2')?.addEventListener('click', () => openAuthModal(false));
    
    // --- Fermeture modale auth ---
    document.getElementById('closeModalBtn')?.addEventListener('click', () => {
        if (elements.authModal) elements.authModal.style.display = 'none';
    });

    // --- Fermeture modale rapport ---
    document.getElementById('closeReportModalBtn')?.addEventListener('click', () => {
        if (elements.reportModal) elements.reportModal.style.display = 'none';
    });

    // --- Toggle Login/Register ---
    document.getElementById('toggleAuthLink')?.addEventListener('click', (e) => {
        e.preventDefault();
        isRegisterMode = !isRegisterMode;
        updateAuthModalUI();
    });

    // --- Fermeture au clic extérieur ---
    window.addEventListener('click', (e) => {
        if (e.target === elements.authModal) elements.authModal.style.display = 'none';
        if (e.target === elements.reportModal) elements.reportModal.style.display = 'none';
    });

    // --- Update UI selon l'état de connexion ---
    if (isLoggedIn()) {
        updateLoggedInUI();
    } else {
        resetLoggedOutUI();
    }
}

// Ouvre la modale d'authentification
export function openAuthModal(register = false) {
    isRegisterMode = register;
    updateAuthModalUI();
    if (elements.authModal) elements.authModal.style.display = 'flex';
    elements.fullscreenMenu?.classList.remove('show');
}

function updateAuthModalUI() {
    const modalTitle = document.getElementById('modalTitle');
    const submitBtn = document.getElementById('submitAuthBtn');
    const toggleText = document.getElementById('toggleAuthText');
    const toggleLink = document.getElementById('toggleAuthLink');
    
    if (modalTitle) modalTitle.innerText = isRegisterMode ? "Créer un compte" : "Connexion";
    if (submitBtn) submitBtn.innerText = isRegisterMode ? "S'inscrire" : "Entrer";
    if (toggleText) toggleText.innerText = isRegisterMode ? "Déjà un compte ?" : "Pas encore de compte ?";
    if (toggleLink) toggleLink.innerText = isRegisterMode ? "Se connecter" : "S'inscrire";
}

export function isRegistering() {
    return isRegisterMode;
}

// Met à jour l'UI quand l'utilisateur est connecté
export function updateLoggedInUI() {
    const btn1 = document.getElementById('openLoginBtn');
    const btn2 = document.getElementById('openLoginBtn2');
    
    if (btn1) {
        btn1.innerText = "Déconnexion";
        btn1.onclick = () => { clearSession(); window.location.reload(); };
    }
    if (btn2) {
        btn2.innerText = "Déconnexion";
        btn2.onclick = () => { clearSession(); window.location.reload(); };
    }
}

// Met à jour l'UI quand l'utilisateur est déconnecté
export function resetLoggedOutUI() {
    const btn1 = document.getElementById('openLoginBtn');
    const btn2 = document.getElementById('openLoginBtn2');
    
    if (btn1) {
        btn1.innerText = "Connexion";
        btn1.onclick = () => openAuthModal(false);
    }
    if (btn2) {
        btn2.innerText = "Connexion";
        btn2.onclick = () => openAuthModal(false);
    }
}

// ⚠️ Cette fonction existe encore pour compatibilité avec scan.js et dashboard.js
// Elle redirige vers la vraie page au lieu de cacher/montrer des sections
export function showPage(page) {
    if (page === 'console') window.location.href = 'console.html';
    else if (page === 'dashboard') window.location.href = 'dashboard.html';
    else if (page === 'pricing') window.location.href = 'index.html#pricing';
    else if (page === 'home') window.location.href = 'index.html';
}