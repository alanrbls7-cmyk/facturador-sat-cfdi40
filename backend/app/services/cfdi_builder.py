"""CFDI 4.0 XML builder — constructs the complete unsigned XML tree."""
from datetime import datetime
from decimal import Decimal
from lxml import etree

# SAT Namespaces
CFDI_NS = "http://www.sat.gob.mx/cfd/4"
XSI_NS = "http://www.w3.org/2001/XMLSchema-instance"
TFD_NS = "http://www.sat.gob.mx/TimbreFiscalDigital"

NSMAP = {
    "cfdi": CFDI_NS,
    "xsi": XSI_NS,
    "tfd": TFD_NS,
}

SCHEMA_LOCATION = (
    "http://www.sat.gob.mx/cfd/4 "
    "http://www.sat.gob.mx/sitio_internet/cfd/4/cfdv40.xsd"
)


def _cfdi(tag: str) -> str:
    """Return a fully qualified CFDI tag name."""
    return f"{{{CFDI_NS}}}{tag}"


def _tfd(tag: str) -> str:
    """Return a fully qualified TFD tag name."""
    return f"{{{TFD_NS}}}{tag}"


def _fmt_decimal(value, decimals: int = 2) -> str:
    """Format a number consistently for XML attributes."""
    if isinstance(value, str):
        value = float(value)
    d = Decimal(str(value)).normalize()
    if decimals == 6:
        return f"{d:.6f}"
    return f"{d:.{decimals}f}"


def build_cfdi_xml(
    *,
    emisor_rfc: str,
    emisor_nombre: str,
    emisor_regimen: str,
    receptor_rfc: str,
    receptor_nombre: str,
    receptor_cp: str,
    receptor_regimen: str,
    receptor_uso_cfdi: str,
    conceptos: list[dict],
    serie: str = "A",
    folio: int = 1,
    forma_pago: str = "03",
    metodo_pago: str = "PUE",
    tipo_comprobante: str = "I",
    lugar_expedicion: str = "",
    moneda: str = "MXN",
    tipo_cambio: float = 1.0,
    no_certificado: str = "",
    certificado_b64: str = "",
) -> etree._Element:
    """Build a complete CFDI 4.0 XML tree (unsigned — no Sello yet)."""

    # Calculate totals
    subtotal = sum(Decimal(str(c["importe"])) for c in conceptos)
    iva_total = Decimal("0")
    for c in conceptos:
        if c.get("objeto_imp", "02") == "02" and float(c.get("iva_tasa", 0)) > 0:
            iva_total += Decimal(str(c["importe"])) * Decimal(str(c.get("iva_tasa", 0.16)))
    total = subtotal + iva_total

    now = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")

    # Root element
    root = etree.Element(_cfdi("Comprobante"), nsmap=NSMAP)
    root.set("Version", "4.0")
    root.set("Serie", serie)
    root.set("Folio", str(folio))
    root.set("Fecha", now)
    root.set("FormaPago", forma_pago)
    root.set("MetodoPago", metodo_pago)
    root.set("TipoDeComprobante", tipo_comprobante)
    root.set("LugarExpedicion", lugar_expedicion)
    root.set("Exportacion", "01")
    root.set("Moneda", moneda)
    if tipo_cambio != 1.0:
        root.set("TipoCambio", _fmt_decimal(tipo_cambio, 6))

    root.set("SubTotal", _fmt_decimal(subtotal))
    if iva_total > 0:
        root.set("TotalImpuestosTrasladados", _fmt_decimal(iva_total))
    root.set("Total", _fmt_decimal(total))

    root.set(
        f"{{{XSI_NS}}}schemaLocation",
        f"{CFDI_NS} http://www.sat.gob.mx/sitio_internet/cfd/4/cfdv40.xsd",
    )

    # Cert info (if available)
    if no_certificado:
        root.set("NoCertificado", no_certificado)
    if certificado_b64:
        root.set("Certificado", certificado_b64)

    # === Emisor ===
    emisor_el = etree.SubElement(root, _cfdi("Emisor"))
    emisor_el.set("RFC", emisor_rfc)
    emisor_el.set("Nombre", emisor_nombre)
    emisor_el.set("RegimenFiscal", emisor_regimen)

    # === Receptor ===
    receptor_el = etree.SubElement(root, _cfdi("Receptor"))
    receptor_el.set("RFC", receptor_rfc)
    receptor_el.set("Nombre", receptor_nombre)
    receptor_el.set("DomicilioFiscalCP", receptor_cp)
    receptor_el.set("RegimenFiscalReceptor", receptor_regimen)
    receptor_el.set("UsoCFDI", receptor_uso_cfdi)

    # === Conceptos ===
    conceptos_el = etree.SubElement(root, _cfdi("Conceptos"))

    for c in conceptos:
        concepto_el = etree.SubElement(conceptos_el, _cfdi("Concepto"))
        concepto_el.set("ClaveProdServ", c["clave_prod_serv"])
        if c.get("no_identificacion"):
            concepto_el.set("NoIdentificacion", c["no_identificacion"])
        concepto_el.set("Cantidad", _fmt_decimal(c["cantidad"], 6))
        concepto_el.set("ClaveUnidad", c["clave_unidad"])
        concepto_el.set("Unidad", c.get("unidad", "Servicio"))
        concepto_el.set("Descripcion", c["descripcion"])
        concepto_el.set("ValorUnitario", _fmt_decimal(c["valor_unitario"]))
        concepto_el.set("Importe", _fmt_decimal(c["importe"]))
        concepto_el.set("ObjetoImp", c.get("objeto_imp", "02"))

        # Per-concept taxes (IVA)
        if c.get("objeto_imp", "02") == "02" and float(c.get("iva_tasa", 0)) > 0:
            impuestos_el = etree.SubElement(concepto_el, _cfdi("Impuestos"))
            traslados_el = etree.SubElement(impuestos_el, _cfdi("Traslados"))
            traslado_el = etree.SubElement(traslados_el, _cfdi("Traslado"))
            traslado_el.set("Base", _fmt_decimal(c["importe"]))
            traslado_el.set("Impuesto", "002")  # IVA
            traslado_el.set("TipoFactor", "Tasa")
            traslado_el.set("TasaOCuota", _fmt_decimal(c.get("iva_tasa", 0.16), 6))
            iva_concepto = Decimal(str(c["importe"])) * Decimal(str(c.get("iva_tasa", 0.16)))
            traslado_el.set("Importe", _fmt_decimal(iva_concepto))

    # === Impuestos (summary) ===
    if iva_total > 0:
        impuestos_root = etree.SubElement(root, _cfdi("Impuestos"))
        impuestos_root.set("TotalImpuestosTrasladados", _fmt_decimal(iva_total))
        traslados_root = etree.SubElement(impuestos_root, _cfdi("Traslados"))

        # Group by IVA rate
        grouped = {}
        for c in conceptos:
            if c.get("objeto_imp", "02") == "02" and float(c.get("iva_tasa", 0)) > 0:
                tasa = _fmt_decimal(c.get("iva_tasa", 0.16), 6)
                if tasa not in grouped:
                    grouped[tasa] = {"base": Decimal("0"), "importe": Decimal("0")}
                grouped[tasa]["base"] += Decimal(str(c["importe"]))
                grouped[tasa]["importe"] += Decimal(str(c["importe"])) * Decimal(str(c.get("iva_tasa", 0.16)))

        for tasa, datos in grouped.items():
            traslado_el = etree.SubElement(traslados_root, _cfdi("Traslado"))
            traslado_el.set("Base", _fmt_decimal(datos["base"]))
            traslado_el.set("Impuesto", "002")
            traslado_el.set("TipoFactor", "Tasa")
            traslado_el.set("TasaOCuota", tasa)
            traslado_el.set("Importe", _fmt_decimal(datos["importe"]))

    return root
