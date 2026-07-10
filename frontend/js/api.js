/* === Facturador SAT - CFDI 4.0 — API Client === */

const API_BASE = '/api';

const api = {
    async get(url) {
        const res = await fetch(API_BASE + url);
        if (!res.ok) {
            const err = await res.json().catch(() => ({ detail: res.statusText }));
            throw new Error(err.detail || 'Error del servidor');
        }
        return res.json();
    },

    async post(url, data) {
        const res = await fetch(API_BASE + url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data),
        });
        if (!res.ok) {
            const err = await res.json().catch(() => ({ detail: res.statusText }));
            throw new Error(err.detail || 'Error del servidor');
        }
        return res.json();
    },

    async upload(url, formData) {
        const res = await fetch(API_BASE + url, {
            method: 'POST',
            body: formData,
        });
        if (!res.ok) {
            const err = await res.json().catch(() => ({ detail: res.statusText }));
            throw new Error(err.detail || 'Error del servidor');
        }
        return res.json();
    },

    async put(url, data) {
        const res = await fetch(API_BASE + url, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data),
        });
        if (!res.ok) {
            const err = await res.json().catch(() => ({ detail: res.statusText }));
            throw new Error(err.detail || 'Error del servidor');
        }
        return res.json();
    },

    async delete(url) {
        const res = await fetch(API_BASE + url, { method: 'DELETE' });
        if (!res.ok) {
            const err = await res.json().catch(() => ({ detail: res.statusText }));
            throw new Error(err.detail || 'Error del servidor');
        }
        return res.json();
    },

    downloadUrl(url) {
        return API_BASE + url;
    }
};
