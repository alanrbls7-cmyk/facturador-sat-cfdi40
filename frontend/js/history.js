/* === Facturador SAT — Invoice History === */

async function loadHistory() {
    showLoading();
    try {
        const invoices = await api.get('/invoices');
        renderHistoryTable(invoices);
    } catch (e) {
        document.getElementById('historyTableBody').innerHTML =
            `<tr><td colspan="8" class="text-center text-muted">Error al cargar historial: ${e.message}</td></tr>`;
    } finally {
        hideLoading();
    }
}

function renderHistoryTable(invoices) {
    const tbody = document.getElementById('historyTableBody');
    if (!invoices.length) {
        tbody.innerHTML =
            `<tr><td colspan="8" class="text-center text-muted">No hay facturas todavía. ¡Crea la primera!</td></tr>`;
        return;
    }

    tbody.innerHTML = invoices.map(inv => `
        <tr>
            <td><strong>${inv.serie}${inv.folio}</strong></td>
            <td>${statusBadge(inv.status)}</td>
            <td>${inv.receptor_nombre || ''}</td>
            <td>${inv.receptor_rfc}</td>
            <td class="text-right">${formatMoney(inv.total)}</td>
            <td>${inv.created_at ? new Date(inv.created_at).toLocaleDateString('es-MX') : ''}</td>
            <td>${inv.stamped_at ? new Date(inv.stamped_at).toLocaleDateString('es-MX') : '—'}</td>
            <td>
                ${inv.uuid ? `<a href="${api.downloadUrl('/invoices/' + inv.id + '/xml')}" class="btn btn-sm btn-outline" title="Descargar XML">XML</a>
                 <a href="${api.downloadUrl('/invoices/' + inv.id + '/pdf')}" class="btn btn-sm btn-outline" title="Descargar PDF">PDF</a>` : '—'}
            </td>
        </tr>
    `).join('');
}

async function loadConfig() {
    try {
        const config = await api.get('/config');
        document.getElementById('cfgEmisorRfc').value = config.emisor_rfc || '';
        document.getElementById('cfgEmisorNombre').value = config.emisor_nombre || '';
        document.getElementById('cfgEmisorCp').value = config.emisor_cp || '';
        document.getElementById('cfgEmisorRegimen').value = config.emisor_regimen || '';
        document.getElementById('cfgPacType').value = config.pac_type || 'finkok';
        document.getElementById('cfgPacUsername').value = config.pac_username || '';
        document.getElementById('cfgPacPassword').value = config.pac_password ? '••••••••' : '';

        const hasCSD = !!(config.csd_cert_path);
        document.getElementById('cfgCsdStatus').textContent = hasCSD ? '✓ CSD configurado' : '⚠ No se ha configurado el CSD';
        document.getElementById('cfgCsdStatus').className = hasCSD ? 'text-success' : 'text-error';
    } catch (e) {
        console.error('Error loading config:', e);
    }
}

async function saveConfig() {
    showLoading();
    try {
        const data = {
            emisor_rfc: document.getElementById('cfgEmisorRfc').value,
            emisor_nombre: document.getElementById('cfgEmisorNombre').value,
            emisor_cp: document.getElementById('cfgEmisorCp').value,
            emisor_regimen: document.getElementById('cfgEmisorRegimen').value,
            pac_type: document.getElementById('cfgPacType').value,
            pac_username: document.getElementById('cfgPacUsername').value,
        };
        // Only include PAC password if changed
        const pacPwd = document.getElementById('cfgPacPassword').value;
        if (pacPwd && pacPwd !== '••••••••') {
            data.pac_password = pacPwd;
        }
        await api.put('/config', data);
        alert('Configuración guardada correctamente');
    } catch (e) {
        alert('Error al guardar: ' + e.message);
    } finally {
        hideLoading();
    }
}

async function uploadCSD() {
    const cerFile = document.getElementById('csdCerFile').files[0];
    const keyFile = document.getElementById('csdKeyFile').files[0];
    const keyPassword = document.getElementById('csdKeyPassword').value;
    const masterPassword = document.getElementById('csdMasterPassword').value;

    if (!cerFile || !keyFile) {
        alert('Selecciona ambos archivos (.cer y .key)');
        return;
    }
    if (!keyPassword) {
        alert('Ingresa la contraseña de tu llave privada');
        return;
    }
    if (!masterPassword) {
        alert('Crea una contraseña maestra para proteger tu CSD en esta aplicación');
        return;
    }

    const formData = new FormData();
    formData.append('cer_file', cerFile);
    formData.append('key_file', keyFile);
    formData.append('key_password', keyPassword);
    formData.append('master_password', masterPassword);

    showLoading();
    try {
        const result = await api.upload('/config/csd/upload', formData);
        alert(result.message || 'CSD cargado correctamente');
        loadConfig();
    } catch (e) {
        alert('Error al cargar CSD: ' + e.message);
    } finally {
        hideLoading();
    }
}
