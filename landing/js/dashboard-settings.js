import { api } from './api.js';
import { showConfirm } from './ui.js';

export function initSettings() {
    loadWebhook();
    initSaveWebhook();
    initTestAlert();
}

async function loadWebhook() {
    const input = document.getElementById('webhookInput');
    if (!input) return;

    try {
        const data = await api.getWebhook();
        input.value = data.webhook_url || '';
    } catch (error) {
        console.error("Erreur chargement webhook:", error);
    }
}

function initSaveWebhook() {
    const btn = document.getElementById('saveWebhookBtn');
    if (!btn) return;

    btn.addEventListener('click', async () => {
        const input = document.getElementById('webhookInput');
        const resultDiv = document.getElementById('webhookResult');
        const url = input.value.trim();

        btn.disabled = true;
        btn.innerText = "Enregistrement...";

        try {
            await api.setWebhook(url);
            resultDiv.style.display = 'block';
            resultDiv.style.background = 'rgba(39, 201, 63, 0.2)';
            resultDiv.style.color = '#27c93f';
            resultDiv.innerText = '✅ Webhook enregistré avec succès.';

            setTimeout(() => resultDiv.style.display = 'none', 3000);
        } catch (error) {
            resultDiv.style.display = 'block';
            resultDiv.style.background = 'rgba(255, 75, 75, 0.2)';
            resultDiv.style.color = '#ff4b4b';
            resultDiv.innerText = '❌ ' + error.message;
        } finally {
            btn.disabled = false;
            btn.innerText = "💾 Enregistrer";
        }
    });
}

function initTestAlert() {
    const btn = document.getElementById('testAlertBtn');
    if (!btn) return;

    btn.addEventListener('click', async () => {
        const resultDiv = document.getElementById('webhookResult');
        btn.disabled = true;
        btn.innerText = "Envoi...";

        try {
            await api.testAlert();
            resultDiv.style.display = 'block';
            resultDiv.style.background = 'rgba(22, 28, 187, 0.2)';
            resultDiv.style.color = 'white';
            resultDiv.innerText = '⏳ Alerte créée. Vérifiez votre Discord dans ~1 minute.';
        } catch (error) {
            resultDiv.style.display = 'block';
            resultDiv.style.background = 'rgba(255, 75, 75, 0.2)';
            resultDiv.style.color = '#ff4b4b';
            resultDiv.innerText = '❌ ' + error.message;
        } finally {
            btn.disabled = false;
            btn.innerText = "🧪 Envoyer une alerte de test";
        }
    });
}