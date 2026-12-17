import { api } from './api.js';

let myChart = null;
let isPro = false;

export function setProStatus(status) {
    isPro = status;
    updatePremiumUI();
}

export function initOverview() {
    updatePremiumUI();
    loadOverviewData();
    loadBenchmark();  // 🆕
    initBenchmarkToggle();  // 🆕
}

function updatePremiumUI() {
    const kpiPlan = document.getElementById('kpiPlan');
    const graphTeaser = document.getElementById('graphTeaser');
    if (!kpiPlan) return;

    // 🆕 Récupérer le petit texte sous le plan
    const planSubtext = kpiPlan.nextElementSibling;

    if (isPro) {
        kpiPlan.innerText = "Pro";
        kpiPlan.style.color = "#27c93f";
        if (planSubtext) planSubtext.innerText = "Toutes fonctionnalités actives";
        if (graphTeaser) graphTeaser.style.display = 'none';
    } else {
        kpiPlan.innerText = "Gratuit";
        kpiPlan.style.color = "#faa61a";
        if (planSubtext) planSubtext.innerText = "Passez à Pro";
        if (graphTeaser) graphTeaser.style.display = 'block';
    }
}

async function loadOverviewData() {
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

        const lastScan = scans[scans.length - 1];
        const lastScore = lastScan[3];
        const kpiScore = document.getElementById('kpiScore');
        kpiScore.innerText = lastScore;
        kpiScore.style.color = lastScore < 50 ? "#ff4b4b" : (lastScore < 80 ? "#faa61a" : "#27c93f");
        document.getElementById('kpiTotalScans').innerText = scans.length;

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
        document.getElementById('modalReportContent').innerHTML = marked.parse(data.report);

// 🆕 Ajouter le bouton de téléchargement
const pdfBtn = document.getElementById('downloadPdfBtn');
if (pdfBtn) pdfBtn.remove(); // Éviter les doublons

const btn = document.createElement('button');
btn.id = 'downloadPdfBtn';
btn.className = 'btn-primary';
btn.innerText = '📄 Télécharger le rapport PDF';
btn.style.cssText = 'margin-top: 20px; width: 100%; padding: 12px;';
btn.addEventListener('click', async () => {
    btn.disabled = true;
    btn.innerText = '⏳ Génération du PDF...';
    try {
        const blob = await api.downloadPdf(id);
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `cerbervs-rapport-${id}.pdf`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
        btn.disabled = false;
        btn.innerText = '📄 Télécharger le rapport PDF';
    } catch (error) {
        alert("Erreur PDF : " + error.message);
        btn.disabled = false;
        btn.innerText = '📄 Télécharger le rapport PDF';
    }
});
        document.getElementById('modalReportContent').appendChild(btn);
        document.getElementById('reportModal').style.display = "flex";
    } catch (error) {
        alert("Impossible de charger le rapport.");
    }
}

// --- Chargement du benchmark ---
async function loadBenchmark() {
    const benchmarkValue = document.getElementById('benchmarkValue');
    if (!benchmarkValue) return;

    try {
        const data = await api.benchmark();
        if (data.average_score !== null) {
            benchmarkValue.innerText = `${data.average_score}/100`;
        } else {
            benchmarkValue.innerText = "Pas encore de données";
            benchmarkValue.style.color = "var(--text-muted)";
        }
    } catch (error) {
        console.log("Erreur benchmark:", error);
    }
}

// --- Toggle de l'explication du benchmark ---
export function initBenchmarkToggle() {
    const toggle = document.getElementById('benchmarkToggle');
    const explanation = document.getElementById('benchmarkExplanation');
    const icon = document.getElementById('benchmarkIcon');
    
    if (!toggle) return;
    
    toggle.addEventListener('click', () => {
        const isHidden = explanation.style.display === 'none';
        explanation.style.display = isHidden ? 'block' : 'none';
        icon.style.transform = isHidden ? 'rotate(180deg)' : 'rotate(0deg)';
    });
}