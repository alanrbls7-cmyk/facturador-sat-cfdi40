/* === Facturador SAT - Paso 1: CSF Upload === */

const CsfStep = {
    extractedData: null,

    init() {
        const dropZone = document.getElementById('csfDropZone');
        const fileInput = document.getElementById('csfFileInput');
        const fileBtn = document.getElementById('csfFileBtn');

        dropZone.addEventListener('click', () => fileInput.click());
        fileBtn.addEventListener('click', (e) => { e.stopPropagation(); fileInput.click(); });

        dropZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropZone.classList.add('dragover');
        });
        dropZone.addEventListener('dragleave', () => {
            dropZone.classList.remove('dragover');
        });
        dropZone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
            const file = e.dataTransfer.files[0];
            if (file && file.type === 'application/pdf') {
                this.uploadFile(file);
            } else {
                alert('Solo se aceptan archivos PDF');
            }
        });

        fileInput.addEventListener('change', () => {
            const file = fileInput.files[0];
            if (file) this.uploadFile(file);
        });
    },

    async uploadFile(file) {
        showLoading();
        const formData = new FormData();
        formData.append('file', file);

        try {
            const result = await api.upload('/csf/upload', formData);
            this.extractedData = result;
            this.showResult(result);
        } catch (e) {
            alert('Error al procesar el PDF: ' + e.message);
        } finally {
            hideLoading();
        }
    },

    showResult(data) {
        document.getElementById('csfDropZone').classList.add('hidden');
        document.getElementById('csfResult').classList.remove('hidden');

        document.getElementById('csfRfc').textContent = data.rfc || '—';
        document.getElementById('csfNombre').textContent = data.nombre || '—';
        document.getElementById('csfCp').textContent = data.codigo_postal || '—';
        document.getElementById('csfRegimen').textContent = data.regimen_fiscal || '—';

        // Confidence
        const confEl = document.getElementById('csfConfidence');
        confEl.classList.remove('hidden');
        const pct = Math.round(data.confidence * 100);
        const cls = pct >= 80 ? 'high' : (pct >= 50 ? 'medium' : 'low');
        confEl.innerHTML = `
            <p><strong>Confianza de extracción: ${pct}%</strong></p>
            <div class="confidence-bar"><div class="fill ${cls}" style="width:${pct}%"></div></div>`;

        if (data.warnings && data.warnings.length > 0) {
            confEl.innerHTML += `<div class="alert alert-warning mt-2">${data.warnings.join('<br>')}</div>`;
        }

        // Enable Next
        document.getElementById('step1Next').disabled = false;

        // Also pre-fill step 2 edit fields
        document.getElementById('vfyRfc').value = data.rfc || '';
        document.getElementById('vfyNombre').value = data.nombre || '';
        document.getElementById('vfyCp').value = data.codigo_postal || '';
        document.getElementById('vfyRegimenCodigo').value = data.regimen_codigo || '';
        document.getElementById('vfyRegimen').value = data.regimen_fiscal || '';
    },

    async saveAndContinue() {
        if (!this.extractedData) return;
        showLoading();
        try {
            await api.post('/csf/save', {
                rfc: document.getElementById('vfyRfc').value,
                nombre: document.getElementById('vfyNombre').value,
                codigo_postal: document.getElementById('vfyCp').value,
                regimen_fiscal: document.getElementById('vfyRegimen').value,
                regimen_codigo: document.getElementById('vfyRegimenCodigo').value,
            });
            AppState.emisor = {
                rfc: document.getElementById('vfyRfc').value,
                nombre: document.getElementById('vfyNombre').value,
                cp: document.getElementById('vfyCp').value,
                regimen: document.getElementById('vfyRegimenCodigo').value,
                regimen_full: document.getElementById('vfyRegimen').value,
            };
        } catch (e) {
            alert('Error al guardar: ' + e.message);
        } finally {
            hideLoading();
        }
    }
};
