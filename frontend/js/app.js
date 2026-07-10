/* === Facturador SAT - CFDI 4.0 — Main App State & Navigation === */

const AppState = {
    // Emisor (from CSF)
    emisor: null,
    // Client / Receptor
    cliente: null,
    // Invoice data
    conceptos: [],
    formaPago: '03',
    metodoPago: 'PUE',
    tipoComprobante: 'I',
    moneda: 'MXN',
    tipoCambio: 1.0,
    usoCFDI: 'G01',
    currentStep: 1,
    currentTab: 'nueva', // 'nueva' | 'historial' | 'config'

    totals() {
        const subtotal = this.conceptos.reduce((s, c) => s + (c.importe || 0), 0);
        const iva = this.conceptos
            .filter(c => c.objeto_imp === '02' && c.iva_tasa > 0)
            .reduce((s, c) => s + (c.importe || 0) * (c.iva_tasa || 0.16), 0);
        return {
            subtotal: Math.round(subtotal * 100) / 100,
            iva: Math.round(iva * 100) / 100,
            total: Math.round((subtotal + iva) * 100) / 100,
        };
    },

    reset() {
        this.cliente = null;
        this.conceptos = [{ id: 1, clave_prod_serv: '85121606', cantidad: 1, clave_unidad: 'E48', unidad: 'Servicio', descripcion: '', valor_unitario: 0, importe: 0, objeto_imp: '02', iva_tasa: 0.16 }];
        this.formaPago = '03';
        this.metodoPago = 'PUE';
        this.tipoComprobante = 'I';
        this.moneda = 'MXN';
        this.usoCFDI = 'G01';
        this.currentStep = 1;
    }
};

// Initialize
AppState.reset();

function navigate(tab) {
    AppState.currentTab = tab;
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    document.querySelector(`[data-tab="${tab}"]`).classList.add('active');

    document.getElementById('tab-nueva').classList.add('hidden');
    document.getElementById('tab-historial').classList.add('hidden');
    document.getElementById('tab-config').classList.add('hidden');

    if (tab === 'nueva') {
        document.getElementById('tab-nueva').classList.remove('hidden');
        renderWizard();
    } else if (tab === 'historial') {
        document.getElementById('tab-historial').classList.remove('hidden');
        loadHistory();
    } else if (tab === 'config') {
        document.getElementById('tab-config').classList.remove('hidden');
        loadConfig();
    }
}

function showLoading() {
    document.getElementById('loadingOverlay').classList.remove('hidden');
}
function hideLoading() {
    document.getElementById('loadingOverlay').classList.add('hidden');
}

function formatMoney(val) {
    return '$' + Number(val).toLocaleString('es-MX', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function statusBadge(status) {
    const map = { draft: 'Borrador', stamped: 'Timbrada', error: 'Error', cancelled: 'Cancelada' };
    return `<span class="status-badge ${status}">${map[status] || status}</span>`;
}
