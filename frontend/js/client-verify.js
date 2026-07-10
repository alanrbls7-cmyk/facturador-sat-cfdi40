/* === Facturador SAT - Paso 2: Verify/Edit Emisor Data === */

const VerifyStep = {
    init() {
        // No specific init needed; the fields are pre-filled by CsfStep
    },

    getData() {
        return {
            rfc: document.getElementById('vfyRfc').value,
            nombre: document.getElementById('vfyNombre').value,
            cp: document.getElementById('vfyCp').value,
            regimen_codigo: document.getElementById('vfyRegimenCodigo').value,
            regimen_full: document.getElementById('vfyRegimen').value,
        };
    }
};
