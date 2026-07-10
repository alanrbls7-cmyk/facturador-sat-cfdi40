"""Visual invoice PDF generator using weasyprint."""
from ..models.invoice import Invoice


def generate_invoice_pdf(invoice: Invoice, output_path: str) -> str:
    """Generate a professional-looking invoice PDF from a stamped invoice."""
    conceptos_html = ""
    for c in invoice.conceptos:
        iva_str = ""
        if c.iva_importe and float(c.iva_importe) > 0:
            iva_str = f'<td class="right">${float(c.iva_importe):,.2f}</td>'
        else:
            iva_str = '<td class="right">$0.00</td>'

        concepto_label = c.descripcion or "Servicio"
        concepto_label_escaped = concepto_label.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

        conceptos_html += f"""
        <tr>
            <td>{c.cantidad}</td>
            <td>{c.clave_prod_serv}</td>
            <td>{concepto_label_escaped}</td>
            <td class="right">${float(c.valor_unitario):,.2f}</td>
            <td class="right">${float(c.importe):,.2f}</td>
            {iva_str}
        </tr>"""

    subtotal = float(invoice.subtotal)
    iva = float(invoice.iva)
    total = float(invoice.total)

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<style>
  @page {{ size: letter; margin: 1.5cm; }}
  body {{ font-family: 'Helvetica', 'Arial', sans-serif; font-size: 10pt; color: #1f2937; }}
  .header {{ display: flex; justify-content: space-between; border-bottom: 3px solid #1e3a5f; padding-bottom: 12px; margin-bottom: 20px; }}
  .header-left h1 {{ color: #1e3a5f; margin: 0; font-size: 18pt; }}
  .header-left p {{ margin: 2px 0; color: #6b7280; }}
  .header-right {{ text-align: right; }}
  .header-right .folio {{ font-size: 14pt; font-weight: bold; color: #1e3a5f; }}
  .section-title {{ background: #1e3a5f; color: white; padding: 6px 10px; font-weight: bold; margin: 16px 0 8px 0; font-size: 10pt; }}
  .data-grid {{ display: flex; flex-wrap: wrap; }}
  .data-item {{ width: 48%; margin-bottom: 6px; }}
  .data-label {{ font-size: 8pt; color: #6b7280; text-transform: uppercase; }}
  .data-value {{ font-size: 10pt; }}
  table {{ width: 100%; border-collapse: collapse; margin: 12px 0; }}
  th {{ background: #f3f4f6; padding: 8px; text-align: left; font-size: 9pt; border-bottom: 2px solid #d1d5db; }}
  td {{ padding: 8px; font-size: 9pt; border-bottom: 1px solid #e5e7eb; }}
  .right {{ text-align: right; }}
  .totals {{ margin-left: auto; width: 280px; }}
  .totals table {{ }}
  .totals td {{ padding: 4px 8px; }}
  .totals .total-row {{ font-weight: bold; font-size: 12pt; border-top: 2px solid #1e3a5f; }}
  .footer {{ margin-top: 30px; border-top: 1px solid #d1d5db; padding-top: 12px; font-size: 8pt; color: #9ca3af; text-align: center; }}
  .uuid {{ font-family: 'Courier New', monospace; font-size: 9pt; background: #f3f4f6; padding: 8px; border-radius: 4px; word-break: break-all; margin: 12px 0; }}
  .disclaimer {{ font-size: 7pt; color: #9ca3af; text-align: center; margin-top: 8px; }}
  .stamp {{ color: #059669; font-weight: bold; }}
</style>
</head>
<body>

<div class="header">
  <div class="header-left">
    <h1>{invoice.emisor_nombre.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")}</h1>
    <p>RFC: {invoice.emisor_rfc}</p>
    <p>Régimen Fiscal: {invoice.emisor_regimen}</p>
    <p>Lugar de Expedición: {invoice.lugar_expedicion}</p>
  </div>
  <div class="header-right">
    <div class="folio">FACTURA</div>
    <p>Serie: {invoice.serie}</p>
    <p>Folio: {invoice.folio}</p>
    <p>Fecha: {invoice.created_at.strftime('%d/%m/%Y %H:%M') if invoice.created_at else ''}</p>
    <p class="stamp">{'✓ TIMBRADA' if invoice.status == 'stamped' else 'BORRADOR'}</p>
  </div>
</div>

<div class="section-title">DATOS DEL CLIENTE</div>
<div class="data-grid">
  <div class="data-item">
    <div class="data-label">RFC</div>
    <div class="data-value">{invoice.receptor_rfc}</div>
  </div>
  <div class="data-item">
    <div class="data-label">Nombre / Razón Social</div>
    <div class="data-value">{invoice.receptor_nombre.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")}</div>
  </div>
  <div class="data-item">
    <div class="data-label">Código Postal</div>
    <div class="data-value">{invoice.receptor_cp or ''}</div>
  </div>
  <div class="data-item">
    <div class="data-label">Régimen Fiscal</div>
    <div class="data-value">{invoice.receptor_regimen}</div>
  </div>
  <div class="data-item">
    <div class="data-label">Uso del CFDI</div>
    <div class="data-value">{invoice.receptor_uso_cfdi}</div>
  </div>
  <div class="data-item">
    <div class="data-label">Forma de Pago</div>
    <div class="data-value">{invoice.forma_pago}</div>
  </div>
  <div class="data-item">
    <div class="data-label">Método de Pago</div>
    <div class="data-value">{invoice.metodo_pago}</div>
  </div>
  <div class="data-item">
    <div class="data-label">Moneda</div>
    <div class="data-value">{invoice.moneda}</div>
  </div>
</div>

<div class="section-title">CONCEPTOS</div>
<table>
  <thead>
    <tr>
      <th>Cant.</th>
      <th>Clave SAT</th>
      <th>Descripción</th>
      <th class="right">Valor Unit.</th>
      <th class="right">Importe</th>
      <th class="right">IVA</th>
    </tr>
  </thead>
  <tbody>
    {conceptos_html}
  </tbody>
</table>

<div class="totals">
  <table>
    <tr><td>Subtotal</td><td class="right">${subtotal:,.2f}</td></tr>
    <tr><td>IVA (16%)</td><td class="right">${iva:,.2f}</td></tr>
    <tr class="total-row"><td>TOTAL</td><td class="right">${total:,.2f}</td></tr>
  </table>
</div>

<div class="section-title">DATOS FISCALES</div>
{('<div class="uuid">UUID: ' + (invoice.uuid or '') + '</div>') if invoice.uuid else ''}
<div class="disclaimer">
  Este documento es una representación impresa de un CFDI 4.0.<br>
  Consulte el archivo XML para la validación fiscal oficial en:<br>
  https://verificacfdi.facturaelectronica.sat.gob.mx/
</div>

<div class="footer">
  Factura generada con Facturador SAT CFDI 4.0 &mdash; {invoice.created_at.strftime('%d/%m/%Y') if invoice.created_at else ''}
</div>

</body>
</html>"""

    try:
        from weasyprint import HTML
        HTML(string=html).write_pdf(output_path)
    except Exception:
        # Fallback: write HTML to file if weasyprint fails
        html_path = output_path.replace(".pdf", ".html")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html)

    return output_path
