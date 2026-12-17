import { isLoggedIn } from './auth.js';
import { initOverview, setProStatus as setOverviewPro } from './dashboard-overview.js';
import { initAssets, setProStatus as setAssetsPro } from './dashboard-assets.js';
import { initSettings } from './dashboard-settings.js';

export function setProStatus(status) {
    setOverviewPro(status);
    setAssetsPro(status);
}

export function initDashboard() {
    if (!isLoggedIn()) {
        window.location.href = 'index.html';
        return;
    }

    // --- Navigation entre les onglets de la sidebar ---
    document.querySelectorAll('.dash-nav').forEach(nav => {
        nav.addEventListener('click', () => {
            document.querySelectorAll('.dash-nav').forEach(n => n.classList.remove('active'));
            nav.classList.add('active');
            const tab = nav.getAttribute('data-tab');
            document.querySelectorAll('.dash-pane').forEach(p => p.style.display = 'none');
            const pane = document.getElementById(`pane-${tab}`);
            if (pane) pane.style.display = 'block';
        });
    });

    // --- Initialisation des modules ---
    initOverview();
    initAssets();
    initSettings();
}