import { API_URL } from './config.js';
import { getToken } from './auth.js';

async function request(endpoint, options = {}) {
    const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
    const token = getToken();
    if (token) headers['Authorization'] = `Bearer ${token}`;

    const response = await fetch(`${API_URL}${endpoint}`, { ...options, headers });
    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        const error = new Error(data.detail || `Erreur ${response.status}`);
        error.status = response.status;
        error.data = data;
        throw error;
    }
    return data;
}

export const api = {
    // Auth
    register: (email, password) => request('/auth/register', { method: 'POST', body: JSON.stringify({ email, password }) }),
    login: (email, password) => request('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) }),
    me: () => request('/auth/me'),
    upgrade: () => request('/auth/upgrade', { method: 'POST' }),

    // Scan
    scan: (target) => request('/scan', { method: 'POST', body: JSON.stringify({ target }) }),

    // Historique
    history: () => request('/history'),
    report: (id) => request(`/history/${id}`),

    // 🆕 Assets (Inventaire des sites)
    assets: () => request('/assets'),
    addAsset: (target) => request('/assets', { method: 'POST', body: JSON.stringify({ target }) }),
    deleteAsset: (id) => request(`/assets/${id}`, { method: 'DELETE' }),
    updateFrequency: (id, frequency) => request(`/assets/${id}/frequency`, { method: 'PATCH', body: JSON.stringify({ frequency }) }),

    // 🆕 Assets (Inventaire des sites)
    assets: () => request('/assets'),
    addAsset: (target) => request('/assets', { method: 'POST', body: JSON.stringify({ target }) }),
    deleteAsset: (id) => request(`/assets/${id}`, { method: 'DELETE' }),
    updateFrequency: (id, frequency) => request(`/assets/${id}/frequency`, { method: 'PATCH', body: JSON.stringify({ frequency }) }),
    verifyAsset: (id) => request(`/assets/${id}/verify`, { method: 'POST' }),   // 🆕
    
    // Benchmark
    benchmark: () => request('/benchmark'),

    // 🆕 Assets (Inventaire des sites)
    verifyAsset: (id) => request(`/assets/${id}/verify`, { method: 'POST' }),

    // 🆕 Webhook + Alertes
    getWebhook: () => request('/auth/webhook'),
    setWebhook: (webhook_url) => request('/auth/webhook', { method: 'POST', body: JSON.stringify({ webhook_url }) }),
    testAlert: () => request('/alerts/test', { method: 'POST' }),
};

