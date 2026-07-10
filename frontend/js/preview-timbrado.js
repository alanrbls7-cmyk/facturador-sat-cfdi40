/* === Facturador SAT - Paso 4: Preview & Timbrar === */

const TimbradoStep = {
    async submit(action) {
        const cliente = InvoiceForm.collectClientData();
        if (!cliente.rfc || !cliente.nombre) {
            alert('Por favor ingresa los datos del cliente (RFC y Nombre)');
            return;
        }

        const conceptos = InvoiceForm.collectData();
        if (conceptos.length === 0 || conceptos.every(c => c.importe <= 0)) {
            alert('Agrega al menos un concepto con importe mayor a $0');
            return;
        }

        const emisor = AppState.emisor;
        if (!emisor) {
            alert('Primero sube tu CSF en el Paso 1');
            return;
        }

        let csdPassword = null;
        if (action === 'stamp') {
            csdPassword = document.getElementById('csdPassword').value;
            if (!csdPassword) {
                alert('Ingresa la contraseña de tu llave privada (CSD)');
                return;
            }
        }

        showLoading();
        try {
            const payload = {
                action: action,
                emisor_rfc: emisor.rfc,
                emisor_nombre: emisor.nombre,
                emisor_regimen: emisor.regimen,
                lugar_expedicion: emisor.cp,
                receptor: cliente,
                serie: 'A',
                conceptos: conceptos,
                forma_pago: AppState.formaPago,
                metodo_pago: AppState.metodoPago,
                tipo_comprobante: AppState.tipoComprobante,
                moneda: AppState.moneda,
                tipo_cambio: AppState.tipoCambio,
                csd_password: csdPassword,
            };

            const result = await api.post('/invoices', payload);

            if (result.success) {
                if (action === 'stamp') {
                    this.showResultSuccess(result);
                } else {
                    // Draft preview
                    this.showPreview(result);
                }
            } else {
                this.showResultError(result);
            }
        } catch (e) {
            alert('Error: ' + e.message);
        } finally {
            hideLoading();
        }
    },

    showPreview(result) {
        document.getElementById('previewContent').classList.remove('hidden');
        document.getElementById('previewInvoiceId').textContent = '#' + result.invoice_id;
        const t = AppState.totals();
        document.getElementById('previewSubtotal').textContent = formatMoney(t.subtotal);
        document.getElementById('previewIVA').textContent = formatMoney(t.iva);
        document.getElementById('previewTotal').textContent = formatMoney(t.total);

        // Show CSD password field for next action
        document.getElementById('csdPasswordGroup').classList.remove('hidden');
    },

    showResultSuccess(result) {
        goToStep(5);
        document.getElementById('resultSuccess').classList.remove('hidden');
        document.getElementById('resultError').classList.add('hidden');
        document.getElementById('resultUUID').textContent = result.uuid;
        document.getElementById('resultInvoiceId').textContent = result.invoice_id;

        // Store for download
        this.lastResult = result;
    },

    showResultError(result) {
        goToStep(5);
        document.getElementById('resultError').classList.remove('hidden');
        document.getElementById('resultSuccess').classList.add('hidden');
        document.getElementById('errorMessage').textContent = result.error || 'Error desconocido';
        if (result.invoice_id) {
            document.getElementById('errorInvoiceId').textContent = 'Factura #' + result.invoice_id + ' guardada como borrador';
        }
    },

    lastResult: null,
};
