import { api } from './api.js';
import { isLoggedIn } from './auth.js';
import { showPage } from './ui.js';

let myChart = null;
let isPro = false;

export function setProStatus(status) {
    isPro = status;
}

export function initDashboard() {
    const navHistoryBtn = document.getElementById('navHistoryBtn');
    navHistoryBtn.addEventListener('click', async (e) => {
        e.preventDefault();
        if (!isLoggedIn()) {
            alert("Connectez-vous pour voir votre espace.");
            document.getElementById('openLoginBtn').click();
            return;
        }
        await openDashboard();
    });

    // Onglets de la sidebar
    document.querySelectorAll('.dash-nav').forEach(nav => {
        nav.addEventListener('click', () => {
            document.querySelectorAll('.dash-nav').forEach(n => n.classList.remove('active'));
            nav.classList.add('active');
            const tab = nav.getAttribute('data-tab');
            document.querySelectorAll('.dash-pane').forEach(p => p.style.display = 'none');
            document.getElementById(`pane-${tab}`).style.display = 'block';
        });
    });

    // Bouton "Retour au site"
    document.getElementById('closeDashboardBtn')?.addEventListener('click', () => {
        showPage('console');
    });

    // Bouton "Enregistrer la planification"
    document.getElementById('saveScheduleBtn')?.addEventListener('click', saveSchedule);
}

async function openDashboard() {
    showPage('dashboard');
    updatePremiumUI();
    await loadDashboardData();
    await loadScheduleData();
}

function updatePremiumUI() {
    const kpiPlan = document.getElementById('kpiPlan');
    const graphTeaser = document.getElementById('graphTeaser');
    const autoPremiumBlur = document.getElementById('autoPremiumBlur');

    if (isPro) {
        kpiPlan.innerText = "Pro";
        kpiPlan.style.color = "#27c93f";
        graphTeaser.style.display = 'none';
        autoPremiumBlur.style.display = 'none';
    } else {
        kpiPlan.innerText = "Gratuit";
        kpiPlan.style.color = "#faa61a";
        graphTeaser.style.display = 'block';
        autoPremiumBlur.style.display = 'flex';
    }
}

async function loadDashboardData() {
    const historyList = document.getElementById('historyList');
    historyList.innerHTML = '<p style="text-align: center; color: var(--text-muted);">Chargement...</p>';

    try {
        const scans = await api.history();

        if (scans.length === 0) {
            historyList.innerHTML = '<p style="text-align: center; color: var(--text-muted);">Aucun scan effectué.</p>';
            document.getElementById('kpiScore').innerText = "--";
            document.getElementById('kpiTotalScans').innerText = "0";
            if (myChart) { myChart.destroy(); myChart = null; }
            return;
        }

        const labels = [];
        const dataScores = [];
        historyList.innerHTML = '';

        // KPIs
        const lastScan = scans[scans.length - 1];
        const lastScore = lastScan[3];
        const kpiScore = document.getElementById('kpiScore');
        kpiScore.innerText = lastScore;
        kpiScore.style.color = lastScore < 50 ? "#ff4b4b" : (lastScore < 80 ? "#faa61a" : "#27c93f");
        document.getElementById('kpiTotalScans').innerText = scans.length;

        // Liste historique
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

        // Graphique
        labels.reverse();
        dataScores.reverse();
        renderChart(labels, dataScores);

    } catch (error) {
        historyList.innerHTML = '<p style="text-align: center; color: #ff4b4b;">Erreur de connexion.</p>';
    }
}

function renderChart(labels, dataScores) {
    if (myChart) myChart.destroy();
    const ctx = document.getElementById('scoreChart').getContext('2d');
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
        document.getElementById('autoTarget').value = schedule.target || "";
        document.getElementById('autoFrequency').value = schedule.frequency || "disabled";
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