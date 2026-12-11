import { isLoggedIn, clearSession } from './auth.js';

const elements = {};
let isRegisterMode = false;

export function initUI() {
    elements.fullscreenMenu = document.getElementById('fullscreenMenu');
    elements.authModal = document.getElementById('authModal');
    elements.reportModal = document.getElementById('reportModal');

    document.getElementById('menuBtn')?.addEventListener('click', () => {
        elements.fullscreenMenu?.classList.add('show');
    });
    document.getElementById('closeMenuBtn')?.addEventListener('click', () => {
        elements.fullscreenMenu?.classList.remove('show');
    });

    document.querySelectorAll('.menu-link').forEach(link => {
        link.addEventListener('click', () => {
            elements.fullscreenMenu?.classList.remove('show');
        });
    });

    document.getElementById('openLoginBtn')?.addEventListener('click', () => openAuthModal(false));
    document.getElementById('openLoginBtn2')?.addEventListener('click', () => openAuthModal(false));
    
    document.getElementById('closeModalBtn')?.addEventListener('click', () => {
        if (elements.authModal) elements.authModal.style.display = 'none';
    });

    document.getElementById('closeReportModalBtn')?.addEventListener('click', () => {
        if (elements.reportModal) elements.reportModal.style.display = 'none';
    });

    document.getElementById('toggleAuthLink')?.addEventListener('click', (e) => {
        e.preventDefault();
        isRegisterMode = !isRegisterMode;
        updateAuthModalUI();
    });

    window.addEventListener('click', (e) => {
        if (e.target === elements.authModal) elements.authModal.style.display = 'none';
        if (e.target === elements.reportModal) elements.reportModal.style.display = 'none';
    });

    if (isLoggedIn()) {
        updateLoggedInUI();
    } else {
        resetLoggedOutUI();
    }
}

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

export function showPage(page) {
    if (page === 'console') window.location.href = 'console.html';
    else if (page === 'dashboard') window.location.href = 'dashboard.html';
    else if (page === 'pricing') window.location.href = 'index.html#pricing';
    else if (page === 'home') window.location.href = 'index.html';
}

// ==========================================
// MODALE DE CONFIRMATION / SUCCÈS
// ==========================================
export function showConfirm(options) {
    const { title, message, icon = "⚠️", confirmText = "Confirmer", cancelText = "Annuler", onConfirm, isSuccess = false } = options;
    
    const modal = document.getElementById('confirmModal');
    if (!modal) return;
    
    document.getElementById('confirmIcon').innerText = icon;
    document.getElementById('confirmTitle').innerText = title;
    document.getElementById('confirmMessage').innerText = message;
    document.getElementById('confirmOkBtn').innerText = confirmText;
    document.getElementById('confirmCancelBtn').innerText = cancelText;
    
    // Si c'est un succès (pas besoin d'annuler)
    const cancelBtn = document.getElementById('confirmCancelBtn');
    if (isSuccess) {
        cancelBtn.style.display = 'none';
        document.getElementById('confirmOkBtn').style.flex = '1';
    } else {
        cancelBtn.style.display = 'block';
        document.getElementById('confirmOkBtn').style.flex = '1';
    }
    
    modal.style.display = 'flex';
    
    // Nettoyer les anciens listeners (clone pour éviter les doublons)
    const newOkBtn = document.getElementById('confirmOkBtn').cloneNode(true);
    const newCancelBtn = document.getElementById('confirmCancelBtn').cloneNode(true);
    document.getElementById('confirmOkBtn').replaceWith(newOkBtn);
    document.getElementById('confirmCancelBtn').replaceWith(newCancelBtn);
    
    // Ajouter les nouveaux listeners
    newOkBtn.addEventListener('click', () => {
        modal.style.display = 'none';
        if (onConfirm) onConfirm();
    });
    newCancelBtn.addEventListener('click', () => {
        modal.style.display = 'none';
    });
    
    // Fermeture
    document.getElementById('closeConfirmModalBtn').onclick = () => {
        modal.style.display = 'none';
    };
    
    window.addEventListener('click', (e) => {
        if (e.target === modal) modal.style.display = 'none';
    }, { once: true });
}