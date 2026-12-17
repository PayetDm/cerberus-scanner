import { api } from './api.js';
import { showConfirm } from './ui.js';

let isPro = false;
export function setProStatus(status) {
    isPro = status;
}

let currentVerifyAssetId = null;

// ==========================================
// INITIALISATION
// ==========================================
export function initAssets() {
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

    initVerifyModal();
    loadAssets(); // Chargement initial de la liste au démarrage
}

// ==========================================
// CHARGEMENT DE LA LISTE
// ==========================================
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

            const scoreColor = asset.last_score === null ? '#666'
                : (asset.last_score < 50 ? '#ff4b4b'
                : (asset.last_score < 80 ? '#faa61a' : '#27c93f'));

            const scoreDisplay = asset.last_score === null ? "Non scanné" : `${asset.last_score}/100`;

            // Badge vérifié ou non
            const badgeHTML = asset.verified
                ? '<span style="background: rgba(39, 201, 63, 0.2); color: #27c93f; font-size: 0.7rem; padding: 2px 8px; border-radius: 10px; font-weight: bold; margin-left: 8px;">✓ VÉRIFIÉ</span>'
                : '<span style="background: rgba(250, 166, 26, 0.2); color: #faa61a; font-size: 0.7rem; padding: 2px 8px; border-radius: 10px; font-weight: bold; margin-left: 8px;">⚠️ NON VÉRIFIÉ</span>';

            // Bouton "Vérifier" — seulement si non vérifié ET code présent
            const verifyBtnHTML = (!asset.verified && asset.verification_code)
                ? `<button data-verify="${asset.id}" data-code="${asset.verification_code}" data-target="${asset.target}" style="background: var(--brand-blue); color: white; border: none; padding: 6px 12px; border-radius: 5px; cursor: pointer; font-weight: bold;">🔐 Vérifier</button>`
                : '';

            card.innerHTML = `
                <div style="flex: 1; min-width: 200px;">
                    <p style="color: white; font-weight: bold; font-size: 1.1rem; margin-bottom: 5px;">🌐 ${asset.target} ${badgeHTML}</p>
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
                    ${verifyBtnHTML}
                    <button data-delete="${asset.id}" style="background: transparent; color: #ff4b4b; border: 1px solid #ff4b4b; padding: 6px 12px; border-radius: 5px; cursor: pointer; font-weight: bold;">Supprimer</button>
                </div>
            `;

            // --- Changement de fréquence ---
            card.querySelector('select').addEventListener('change', async (e) => {
                const newFreq = e.target.value;
                const oldFreq = asset.scan_frequency;
                if (newFreq === oldFreq) return;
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

            // --- Bouton Vérifier ---
            const verifyBtn = card.querySelector('[data-verify]');
            if (verifyBtn) {
                verifyBtn.addEventListener('click', () => {
                    openVerifyModal(
                        verifyBtn.dataset.verify,
                        verifyBtn.dataset.code,
                        verifyBtn.dataset.target
                    );
                });
            }

            // --- Bouton Supprimer ---
            card.querySelector('[data-delete]').addEventListener('click', async () => {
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

// ==========================================
// MODALE DE VÉRIFICATION
// ==========================================
function initVerifyModal() {
    const modal = document.getElementById('verifyModal');
    const closeBtn = document.getElementById('closeVerifyModalBtn');
    const cancelBtn = document.getElementById('verifyCancelBtn');
    const checkBtn = document.getElementById('verifyCheckBtn');
    const codeDisplay = document.getElementById('verifyCodeDisplay');

    if (!modal) return;

    const close = () => modal.style.display = 'none';
    closeBtn?.addEventListener('click', close);
    cancelBtn?.addEventListener('click', close);

    // Copier le code au clic
    codeDisplay?.addEventListener('click', () => {
        navigator.clipboard.writeText(codeDisplay.innerText);
        codeDisplay.style.background = 'rgba(39, 201, 63, 0.2)';
        setTimeout(() => codeDisplay.style.background = 'rgba(0,0,0,0.4)', 1000);
    });

    // Bouton "Vérifier maintenant"
    checkBtn?.addEventListener('click', async () => {
        if (!currentVerifyAssetId) return;

        const resultDiv = document.getElementById('verifyResult');
        resultDiv.style.display = 'block';
        resultDiv.style.background = 'rgba(22, 28, 187, 0.2)';
        resultDiv.style.color = 'white';
        resultDiv.innerText = '⏳ Vérification en cours...';
        checkBtn.disabled = true;

        try {
            await api.verifyAsset(currentVerifyAssetId);
            resultDiv.style.background = 'rgba(39, 201, 63, 0.2)';
            resultDiv.style.color = '#27c93f';
            resultDiv.innerText = '✅ Site vérifié avec succès !';

            setTimeout(() => {
                modal.style.display = 'none';
                loadAssets();
            }, 1500);
        } catch (error) {
            resultDiv.style.background = 'rgba(255, 75, 75, 0.2)';
            resultDiv.style.color = '#ff4b4b';
            resultDiv.innerText = '❌ ' + (error.message || 'Vérification échouée.');
        } finally {
            checkBtn.disabled = false;
        }
    });
}

function openVerifyModal(assetId, code, target) {
    currentVerifyAssetId = assetId;
    document.getElementById('verifyTarget').innerText = target;
    document.getElementById('verifyCodeDisplay').innerText = code;
    document.getElementById('verifyResult').style.display = 'none';
    document.getElementById('verifyModal').style.display = 'flex';
}