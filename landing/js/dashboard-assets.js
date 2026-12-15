import { api } from './api.js';
import { showConfirm } from './ui.js';

export function setProStatus(status) {
    // Pas utilisé pour l'instant, mais gardé pour cohérence
}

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

    loadAssets();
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

            const verifiedBadge = asset.verified
                ? '<span style="background: rgba(39, 201, 63, 0.2); color: #27c93f; padding: 3px 10px; border-radius: 12px; font-size: 0.7rem; font-weight: bold; white-space: nowrap;">✓ VÉRIFIÉ</span>'
                : '<span style="background: rgba(250, 166, 26, 0.2); color: #faa61a; padding: 3px 10px; border-radius: 12px; font-size: 0.7rem; font-weight: bold; white-space: nowrap;">⚠️ NON VÉRIFIÉ</span>';

            const verifyBtn = !asset.verified
                ? `<button data-verify="${asset.id}" style="background: var(--brand-blue); color: white; border: none; padding: 6px 12px; border-radius: 5px; cursor: pointer; font-weight: bold; white-space: nowrap;">🔐 Vérifier</button>`
                : '';

            card.innerHTML = `
                <div style="flex: 1; min-width: 200px;">
                    <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 5px; flex-wrap: wrap;">
                        <p style="color: white; font-weight: bold; font-size: 1.1rem; margin: 0;">🌐 ${asset.target}</p>
                        ${verifiedBadge}
                    </div>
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
                    ${verifyBtn}
                    <button data-delete="${asset.id}" style="background: transparent; color: #ff4b4b; border: 1px solid #ff4b4b; padding: 6px 12px; border-radius: 5px; cursor: pointer; font-weight: bold;">Supprimer</button>
                </div>
            `;

            // Changement de fréquence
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

            // Bouton Vérifier
            card.querySelector('[data-verify]')?.addEventListener('click', () => openVerifyModal(asset));

            // Suppression
            card.querySelector('button[data-delete]').addEventListener('click', async () => {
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

function openVerifyModal(asset) {
    const modal = document.getElementById('verifyModal');
    if (!modal) {
        console.error("❌ Modale verifyModal introuvable dans dashboard.html");
        return;
    }

    document.getElementById('verifyTarget').innerText = asset.target;
    document.getElementById('verifyCode').innerText = asset.verification_code || '';
    modal.style.display = 'flex';

    const copyBtn = document.getElementById('copyVerifyCodeBtn');
    copyBtn.onclick = () => {
        navigator.clipboard.writeText(asset.verification_code).then(() => {
            copyBtn.innerText = '✅ Copié !';
            setTimeout(() => copyBtn.innerText = '📋 Copier', 2000);
        }).catch(() => {
            alert("Impossible de copier. Sélectionnez le code manuellement.");
        });
    };

    const verifyNowBtn = document.getElementById('verifyNowBtn');
    verifyNowBtn.onclick = async () => {
        verifyNowBtn.disabled = true;
        verifyNowBtn.innerHTML = '⏳ Vérification...';

        try {
            await api.verifyAsset(asset.id);
            modal.style.display = 'none';
            await loadAssets();
            showConfirm({
                icon: '🎉',
                title: 'Site vérifié !',
                message: `${asset.target} est maintenant vérifié. Le scan automatique est activé.`,
                confirmText: 'OK',
                isSuccess: true
            });
        } catch (error) {
            verifyNowBtn.disabled = false;
            verifyNowBtn.innerHTML = '✓ Vérifier maintenant';
            alert(error.message);
        }
    };

    document.getElementById('closeVerifyModalBtn').onclick = () => modal.style.display = 'none';
    document.getElementById('verifyCancelBtn').onclick = () => modal.style.display = 'none';
}