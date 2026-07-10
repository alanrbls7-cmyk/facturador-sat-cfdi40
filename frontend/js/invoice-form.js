/* === Facturador SAT - Paso 3: Invoice Form === */

const InvoiceForm = {
    nextConceptoId: 2,

    init() {
        this.nextConceptoId = 2;
        document.getElementById('addConceptoBtn').addEventListener('click', () => this.addConcepto());
        document.getElementById('conceptosBody').addEventListener('input', () => this.updateAll());
        document.getElementById('conceptosBody').addEventListener('click', (e) => {
            if (e.target.classList.contains('remove-concepto-btn')) {
                const row = e.target.closest('tr');
                if (document.querySelectorAll('.concepto-row').length > 1) {
                    row.remove();
                    this.updateAll();
                }
            }
        });
    },

    addConcepto() {
        const id = this.nextConceptoId++;
        const tbody = document.getElementById('conceptosBody');
        const row = document.createElement('tr');
        row.className = 'concepto-row';
        row.innerHTML = `
            <td><input type="number" class="cantidad" value="1" min="0.000001" step="0.000001" style="width:70px"></td>
            <td><input type="text" class="clave" value="85121606" style="width:100px"></td>
            <td><input type="text" class="descripcion" value="" style="width:200px"></td>
            <td><input type="number" class="vunitario" value="0" min="0" step="0.01" style="width:110px"></td>
            <td><input type="number" class="importe" value="0" min="0" step="0.01" style="width:110px" readonly></td>
            <td><span class="iva-calc">$0.00</span></td>
            <td><button type="button" class="btn btn-sm btn-outline remove-concepto-btn" title="Quitar">&times;</button></td>`;
        tbody.appendChild(row);
    },

    updateAll() {
        let subtotal = 0, ivaTotal = 0;

        document.querySelectorAll('.concepto-row').forEach(row => {
            const cant = parseFloat(row.querySelector('.cantidad').value) || 0;
            const vunit = parseFloat(row.querySelector('.vunitario').value) || 0;
            const importe = Math.round(cant * vunit * 100) / 100;
            const iva = Math.round(importe * 0.16 * 100) / 100;

            row.querySelector('.importe').value = importe.toFixed(2);
            row.querySelector('.iva-calc').textContent = '$' + iva.toFixed(2);

            subtotal += importe;
            ivaTotal += iva;
        });

        subtotal = Math.round(subtotal * 100) / 100;
        ivaTotal = Math.round(ivaTotal * 100) / 100;
        const total = Math.round((subtotal + ivaTotal) * 100) / 100;

        document.getElementById('calcSubtotal').textContent = '$' + subtotal.toFixed(2);
        document.getElementById('calcIVA').textContent = '$' + ivaTotal.toFixed(2);
        document.getElementById('calcTotal').textContent = '$' + total.toFixed(2);
    },

    collectData() {
        const conceptos = [];
        document.querySelectorAll('.concepto-row').forEach(row => {
            const cant = parseFloat(row.querySelector('.cantidad').value) || 0;
            const vunit = parseFloat(row.querySelector('.vunitario').value) || 0;
            const importe = Math.round(cant * vunit * 100) / 100;
            conceptos.push({
                clave_prod_serv: row.querySelector('.clave').value.trim() || '85121606',
                cantidad: cant,
                clave_unidad: 'E48',
                unidad: 'Servicio',
                descripcion: row.querySelector('.descripcion').value.trim() || 'Servicio profesional',
                valor_unitario: Math.round(vunit * 100) / 100,
                importe: importe,
                objeto_imp: '02',
                iva_tasa: 0.16,
            });
        });
        return conceptos;
    },

    collectClientData() {
        AppState.formaPago = document.getElementById('formaPago').value;
        AppState.metodoPago = document.getElementById('metodoPago').value;
        AppState.usoCFDI = document.getElementById('usoCFDI').value;

        if (AppState.cliente) return AppState.cliente;

        return {
            rfc: document.getElementById('receptorRfc').value.toUpperCase().trim(),
            nombre: document.getElementById('receptorNombre').value.trim(),
            codigo_postal: document.getElementById('receptorCp').value.trim(),
            regimen_fiscal: document.getElementById('receptorRegimen').value.trim(),
            uso_cfdi: AppState.usoCFDI,
        };
    }
};
