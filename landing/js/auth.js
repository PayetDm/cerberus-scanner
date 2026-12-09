import { STORAGE_KEYS } from './config.js';

export function getToken() {
    return localStorage.getItem(STORAGE_KEYS.TOKEN);
}

export function getUser() {
    return localStorage.getItem(STORAGE_KEYS.USER);
}

export function setSession(token, email) {
    localStorage.setItem(STORAGE_KEYS.TOKEN, token);
    localStorage.setItem(STORAGE_KEYS.USER, email);
}

export function clearSession() {
    localStorage.removeItem(STORAGE_KEYS.TOKEN);
    localStorage.removeItem(STORAGE_KEYS.USER);
}

export function isLoggedIn() {
    return !!getToken();
}

export function hasUsedTrial() {
    return localStorage.getItem(STORAGE_KEYS.TRIAL_USED) === 'true';
}

export function markTrialUsed() {
    localStorage.setItem(STORAGE_KEYS.TRIAL_USED, 'true');
}