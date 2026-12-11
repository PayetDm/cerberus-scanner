import { api } from './api.js';
import { isLoggedIn } from './auth.js';
import { showConfirm } from './ui.js';

let myChart = null;
let isPro = false;

export function setProStatus(status) {
    isPro = status;
}

export function initDashboard() {
    // Sécurité : on ne devrait pas être ici sans être connecté
    if (!isLoggedIn()) {
        window.location.href = 'index.html';
        return;
    }

    // --- Onglets de la sidebar ---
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

    // --- Bouton "Enregistrer la planification" ---
    document.getElementById('saveScheduleBtn')?.addEventListener('click', saveSchedule);

    // --- Initialisation de l'inventaire des assets ---
    initAssets();

    // --- Charge les données dès l'arrivée sur la page ---
    openDashboard();
}

async function openDashboard() {
    updatePremiumUI();
    await loadDashboardData();
    await loadScheduleData();
    await loadAssets();
}

function updatePremiumUI() {
    const kpiPlan = document.getElementById('kpiPlan');
    const graphTeaser = document.getElementById('graphTeaser');
    const autoPremiumBlur = document.getElementById('autoPremiumBlur');

    if (!kpiPlan) return;

    if (isPro) {
        kpiPlan.innerText = "Pro";
        kpiPlan.style.color = "#27c93f";
        if (graphTeaser) graphTeaser.style.display = 'none';
        if (autoPremiumBlur) autoPremiumBlur.style.display = 'none';
    } else {
        kpiPlan.innerText = "Gratuit";
        kpiPlan.style.color = "#faa61a";
        if (graphTeaser) graphTeaser.style.display = 'block';
        if (autoPremiumBlur) autoPremiumBlur.style.display = 'flex';
    }
}

async function loadDashboardData() {
    const historyList = document.getElementById('historyList');
    if (!historyList) return;

    historyList.innerHTML = '<p style="text-align: center; color: var(--text-muted);">Chargement...</p>';

    try {
        const scans = await api.history();

        if (scans.length === 0) {
            historyList.innerHTML = '<p style="text-align: center; color: var(--text-muted);">Aucun scan effectué pour le moment.</p>';
            document.getElementById('kpiScore').innerText = "--";
            document.getElementById('kpiTotalScans').innerText = "0";
            if (myChart) { myChart.destroy(); myChart = null; }
            return;
        }

        const labels = [];
        const dataScores = [];
        historyList.innerHTML = '';

        // --- KPIs ---
        const lastScan = scans[scans.length - 1];
        const lastScore = lastScan[3];
        const kpiScore = document.getElementById('kpiScore');
        kpiScore.innerText = lastScore;
        kpiScore.style.color = lastScore < 50 ? "#ff4b4b" : (lastScore < 80 ? "#faa61a" : "#27c93f");
        document.getElementById('kpiTotalScans').innerText = scans.length;

        // --- Liste de l'historique ---
        scans.slice().reverse().forEach(scan => {
            const [id, target, date, score] = scan;
            labels.push(date.split(' ')[0]);
            dataScores.push(score);

            const card = document.createElement('div');
            card.style.cssText = 'padding: 20px; border-bottom: 1px solid var(--glass-border); display: flex; justify-content: space-between; align-items: center;';
            card.innerHTML = `
                <div>
                    <p style="color: white; font-weight: bold; font-size: 1.1rem; margin-bottom: 5px;">🎯 ${target}</p>
                    <p style="color: var(--text-muted); font-size: 0.85rem;">${date}</p>
                </div>
                <div style="display: flex; align-items: center; gap: 20px;">
                    <div style="font-size: 1.5rem; font-weight: bold; color: ${score < 50 ? '#ff4b4b' : (score < 80 ? '#faa61a' : '#27c93f')};">
                        ${score}/100
                    </div>
                    <button data-scan-id="${id}" style="background: var(--brand-blue); color: white; border: none; padding: 8px 15px; border-radius: 5px; font-weight: bold; cursor: pointer;">Voir</button>
                </div>
            `;

            card.querySelector('button').addEventListener('click', () => openReport(id));
            historyList.appendChild(card);
        });

        // --- Graphique ---
        labels.reverse();
        dataScores.reverse();
        renderChart(labels, dataScores);

    } catch (error) {
        historyList.innerHTML = '<p style="text-align: center; color: #ff4b4b;">Erreur de connexion.</p>';
        console.error(error);
    }
}

function renderChart(labels, dataScores) {
    if (myChart) myChart.destroy();
    const canvas = document.getElementById('scoreChart');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    myChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: [{
                label: 'Score',
                data: dataScores,
                borderColor: '#161cbb',
                backgroundColor: 'rgba(22, 28, 187, 0.2)',
                borderWidth: 3,
                pointBackgroundColor: '#fff',
                pointBorderColor: '#161cbb',
                pointRadius: 4,
                tension: 0.3,
                fill: true
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                y: { beginAtZero: true, max: 100, ticks: { color: '#a0a5b5' }, grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { ticks: { color: '#a0a5b5' }, grid: { display: false } }
            }
        }
    });
}

async function openReport(id) {
    if (!isPro) {
        alert("Le rapport détaillé est réservé aux membres Pro.");
        return;
    }
    try {
        const data = await api.report(id);
        document.getElementById('modalReportContent').innerHTML = marked.parse(data.report);
        document.getElementById('reportModal').style.display = "flex";
    } catch (error) {
        alert("Impossible de charger le rapport.");
    }
}

async function loadScheduleData() {
    try {
        const schedule = await api.schedule();
        const autoTarget = document.getElementById('autoTarget');
        const autoFrequency = document.getElementById('autoFrequency');
        if (autoTarget) autoTarget.value = schedule.target || "";
        if (autoFrequency) autoFrequency.value = schedule.frequency || "disabled";
    } catch (e) {
        console.log("Erreur chargement schedule", e);
    }
}

async function saveSchedule() {
    if (!isPro) {
        alert("Fonctionnalité réservée aux membres Pro.");
        return;
    }
    const target = document.getElementById('autoTarget').value;
    const frequency = document.getElementById('autoFrequency').value;
    try {
        await api.saveSchedule(target, frequency);
        alert("✅ Planification enregistrée !");
    } catch (error) {
        alert("Erreur : " + error.message);
    }
}

// ==========================================
// INVENTAIRE DES ASSETS (MES SITES)
// ==========================================
function initAssets() {
    document.getElementById('addAssetBtn')?.addEventListener('click', async () => {
        const input = document.getElementById('newAssetInput');
        const target = input.value.trim();
        if (!target) return;

        try {
            await api.addAsset(target);
            input.value = '';
            await loadAssets();
        } catch (error) {
            alert("Erreur : " + error.message);
        }
    });
}

async function loadAssets() {
    const assetsList = document.getElementById('assetsList');
    if (!assetsList) return;

    try {
        const assets = await api.assets();
        
        if (assets.length === 0) {
            assetsList.innerHTML = '<p style="text-align: center; color: var(--text-muted);">Aucun site déclaré. Ajoutez votre premier site ci-dessus.</p>';
            return;
        }

        assetsList.innerHTML = '';

        const frequencyLabels = {
            disabled: "Désactivé",
            daily: "Journalier",
            weekly: "Hebdomadaire",
            monthly: "Mensuel"
        };

        assets.forEach(asset => {
            const card = document.createElement('div');
            card.style.cssText = 'padding: 20px; border-bottom: 1px solid var(--glass-border); display: flex; justify-content: space-between; align-items: center; gap: 20px; flex-wrap: wrap;';
            
            const scoreColor = asset.last_score === null ? '#666' : 
                              (asset.last_score < 50 ? '#ff4b4b' : 
                              (asset.last_score < 80 ? '#faa61a' : '#27c93f'));
            
            const scoreDisplay = asset.last_score === null ? "Non scanné" : `${asset.last_score}/100`;
            
            card.innerHTML = `
                <div style="flex: 1; min-width: 200px;">
                    <p style="color: white; font-weight: bold; font-size: 1.1rem; margin-bottom: 5px;">🌐 ${asset.target}</p>
                    <p style="color: var(--text-muted); font-size: 0.85rem;">
                        Ajouté le ${asset.date_added}
                        ${asset.last_scan_date ? ` • Dernier scan : ${asset.last_scan_date}` : ''}
                    </p>
                </div>
                <div style="display: flex; align-items: center; gap: 15px; flex-wrap: wrap;">
                    <div style="text-align: right;">
                        <p style="color: var(--text-muted); font-size: 0.75rem; margin-bottom: 4px;">Fréquence</p>
                        <select data-freq-id="${asset.id}" style="background: rgba(0,0,0,0.3); color: white; border: 1px solid var(--glass-border); border-radius: 5px; padding: 6px 10px; font-size: 0.85rem; cursor: pointer; outline: none;">
                            <option value="disabled" ${asset.scan_frequency === 'disabled' ? 'selected' : ''}>Désactivé</option>
                            <option value="daily" ${asset.scan_frequency === 'daily' ? 'selected' : ''}>Journalier</option>
                            <option value="weekly" ${asset.scan_frequency === 'weekly' ? 'selected' : ''}>Hebdomadaire</option>
                            <option value="monthly" ${asset.scan_frequency === 'monthly' ? 'selected' : ''}>Mensuel</option>
                        </select>
                    </div>
                    <div style="font-size: 1.2rem; font-weight: bold; color: ${scoreColor}; min-width: 80px; text-align: center;">
                        ${scoreDisplay}
                    </div>
                    <button data-delete="${asset.id}" style="background: transparent; color: #ff4b4b; border: 1px solid #ff4b4b; padding: 6px 12px; border-radius: 5px; cursor: pointer; font-weight: bold;">Supprimer</button>
                </div>
            `;
            
            // Gestion du changement de fréquence avec confirmation
            card.querySelector('select').addEventListener('change', async (e) => {
                const newFreq = e.target.value;
                const oldFreq = asset.scan_frequency;
                
                if (newFreq === oldFreq) return;
                
                // Rollback visuel en attendant la confirmation
                e.target.value = oldFreq;

                if (newFreq === "disabled") {
                    showConfirm({
                        icon: "🛑",
                        title: "Désactiver la surveillance ?",
                        message: `Vous ne recevrez plus d'alertes pour ${asset.target}. Vous pourrez réactiver à tout moment.`,
                        confirmText: "Désactiver",
                        cancelText: "Annuler",
                        onConfirm: async () => {
                            try {
                                await api.updateFrequency(asset.id, newFreq);
                                e.target.value = newFreq;
                                showConfirm({
                                    icon: "✅",
                                    title: "Surveillance désactivée",
                                    message: `La surveillance de ${asset.target} est maintenant désactivée.`,
                                    confirmText: "OK",
                                    isSuccess: true
                                });
                            } catch (error) {
                                alert("Erreur : " + error.message);
                            }
                        }
                    });
                    return;
                }
                
                showConfirm({
                    icon: "⚙️",
                    title: "Changer la fréquence ?",
                    message: `Passer de "${frequencyLabels[oldFreq]}" à "${frequencyLabels[newFreq]}" pour ${asset.target} ?`,
                    confirmText: "Confirmer",
                    cancelText: "Annuler",
                    onConfirm: async () => {
                        try {
                            await api.updateFrequency(asset.id, newFreq);
                            e.target.value = newFreq;
                            showConfirm({
                                icon: "✅",
                                title: "Fréquence mise à jour",
                                message: `${asset.target} sera scanné en mode "${frequencyLabels[newFreq]}".`,
                                confirmText: "OK",
                                isSuccess: true
                            });
                        } catch (error) {
                            alert("Erreur : " + error.message);
                        }
                    }
                });
            });
            
            // Gestion de la suppression
            card.querySelector('button').addEventListener('click', async () => {
                if (!confirm(`Supprimer ${asset.target} de votre inventaire ?`)) return;
                try {
                    await api.deleteAsset(asset.id);
                    await loadAssets();
                } catch (error) {
                    alert("Erreur : " + error.message);
                }
            });
            
            assetsList.appendChild(card);
        });
    } catch (error) {
        assetsList.innerHTML = '<p style="text-align: center; color: #ff4b4b;">Erreur de chargement.</p>';
        console.error(error);
    }
}