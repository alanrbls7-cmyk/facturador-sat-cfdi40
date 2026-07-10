"""Invoice CRUD, stamping, and download router."""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..config import settings
from ..models.invoice import Invoice, InvoiceItem
from ..models.settings_model import Setting
from ..schemas.invoice import InvoiceCreateRequest, InvoiceSummary, InvoiceDetail, StampResult

router = APIRouter()


def get_setting(db: Session, key: str, default: str = "") -> str:
    row = db.query(Setting).filter(Setting.key == key).first()
    return row.value if row else default


@router.post("/invoices", response_model=StampResult)
def create_invoice(data: InvoiceCreateRequest, db: Session = Depends(get_db)):
    """Create a draft invoice or stamp it directly."""
    from ..services.cfdi_builder import build_cfdi_xml
    from ..services.cfdi_signer import sign_cfdi, load_csd_key, load_csd_cert
    from ..services.pac_client import get_pac_client
    from ..services.folio_service import get_next_folio
    from ..utils.validators import redondear

    # Calculate totals
    subtotal = sum(c.importe for c in data.conceptos)
    subtotal = round(subtotal, 2)
    iva = sum(
        c.importe * c.iva_tasa
        for c in data.conceptos
        if c.objeto_imp == "02" and c.iva_tasa > 0
    )
    iva = round(iva, 2)
    total = round(subtotal + iva, 2)
    descuento = 0.0

    # Get next folio
    serie = data.serie or "A"
    folio = get_next_folio(db, serie)

    # Save draft invoice to DB
    invoice = Invoice(
        serie=serie,
        folio=folio,
        emisor_rfc=data.emisor_rfc,
        emisor_nombre=data.emisor_nombre,
        emisor_regimen=data.emisor_regimen,
        receptor_rfc=data.receptor.rfc,
        receptor_nombre=data.receptor.nombre,
        receptor_cp=data.receptor.codigo_postal,
        receptor_regimen=data.receptor.regimen_fiscal,
        receptor_uso_cfdi=data.receptor.uso_cfdi,
        subtotal=subtotal,
        iva=iva,
        total=total,
        descuento=descuento,
        moneda=data.moneda,
        tipo_cambio=data.tipo_cambio,
        forma_pago=data.forma_pago,
        metodo_pago=data.metodo_pago,
        tipo_comprobante=data.tipo_comprobante,
        lugar_expedicion=data.lugar_expedicion,
        exportacion="01",
        status="draft",
    )
    db.add(invoice)
    db.flush()  # Get invoice.id

    # Save conceptos
    for c in data.conceptos:
        item = InvoiceItem(
            invoice_id=invoice.id,
            clave_prod_serv=c.clave_prod_serv,
            no_identificacion=c.no_identificacion or "",
            cantidad=c.cantidad,
            clave_unidad=c.clave_unidad,
            unidad=c.unidad,
            descripcion=c.descripcion,
            valor_unitario=c.valor_unitario,
            importe=c.importe,
            objeto_imp=c.objeto_imp,
            iva_base=c.importe if c.objeto_imp == "02" else None,
            iva_tasa=c.iva_tasa if c.objeto_imp == "02" else None,
            iva_importe=round(c.importe * c.iva_tasa, 2) if c.objeto_imp == "02" and c.iva_tasa > 0 else None,
        )
        db.add(item)

    db.commit()

    # If just draft, return early
    if data.action == "draft":
        return StampResult(
            success=True,
            invoice_id=invoice.id,
        )

    # === STAMP action ===
    if not data.csd_password:
        return StampResult(success=False, error="Contraseña del CSD requerida para timbrar")

    try:
        # Build CFDI XML
        xml_unsigned = build_cfdi_xml(
            emisor_rfc=data.emisor_rfc,
            emisor_nombre=data.emisor_nombre,
            emisor_regimen=data.emisor_regimen,
            receptor_rfc=data.receptor.rfc,
            receptor_nombre=data.receptor.nombre,
            receptor_cp=data.receptor.codigo_postal,
            receptor_regimen=data.receptor.regimen_fiscal,
            receptor_uso_cfdi=data.receptor.uso_cfdi,
            conceptos=[
                {
                    "clave_prod_serv": c.clave_prod_serv,
                    "no_identificacion": c.no_identificacion or "",
                    "cantidad": str(c.cantidad),
                    "clave_unidad": c.clave_unidad,
                    "unidad": c.unidad,
                    "descripcion": c.descripcion,
                    "valor_unitario": str(c.valor_unitario),
                    "importe": str(c.importe),
                    "objeto_imp": c.objeto_imp,
                    "iva_tasa": c.iva_tasa,
                }
                for c in data.conceptos
            ],
            serie=serie,
            folio=folio,
            forma_pago=data.forma_pago,
            metodo_pago=data.metodo_pago,
            tipo_comprobante=data.tipo_comprobante,
            lugar_expedicion=data.lugar_expedicion,
            moneda=data.moneda,
            tipo_cambio=data.tipo_cambio,
        )

        # Load CSD and sign
        with open(settings.CSD_DIR / "certificado.cer", "rb") as f:
            cert_bytes = f.read()
        with open(settings.CSD_DIR / "llave.key.enc", "rb") as f:
            key_enc = f.read()

        from ..utils.crypto import decrypt_csd_key
        salt_b64 = get_setting(db, "csd_key_salt", "")
        import base64
        salt = base64.b64decode(salt_b64) if salt_b64 else b""
        key_pem = decrypt_csd_key(key_enc, salt, data.csd_password)

        key = load_csd_key(key_pem, data.csd_password)
        cert = load_csd_cert(cert_bytes)

        xml_signed = sign_cfdi(xml_unsigned, cert, key)

        # Send to PAC
        pac_type = get_setting(db, "pac_type", "finkok")
        pac_username = get_setting(db, "pac_username", "")
        pac_password = get_setting(db, "pac_password", "")

        client = get_pac_client(pac_type, pac_username, pac_password)
        pac_result = client.stamp(xml_signed)

        if pac_result.success:
            # Update invoice
            invoice.uuid = pac_result.uuid
            invoice.xml_stamped = pac_result.xml
            invoice.status = "stamped"
            invoice.pac_name = pac_type
            invoice.stamped_at = datetime.utcnow()
            db.commit()

            # Save XML file
            xml_path = settings.GENERATED_DIR / f"{invoice.uuid}.xml"
            with open(xml_path, "w", encoding="utf-8") as f:
                f.write(pac_result.xml)

            return StampResult(
                success=True,
                uuid=pac_result.uuid,
                xml=pac_result.xml,
                invoice_id=invoice.id,
            )
        else:
            invoice.status = "error"
            invoice.stamp_error = pac_result.error
            db.commit()
            return StampResult(
                success=False,
                error=pac_result.error,
                invoice_id=invoice.id,
            )

    except Exception as e:
        invoice.status = "error"
        invoice.stamp_error = str(e)
        db.commit()
        return StampResult(
            success=False,
            error=str(e),
            invoice_id=invoice.id,
        )


@router.get("/invoices")
def list_invoices(db: Session = Depends(get_db)):
    """Return all invoices, most recent first."""
    rows = db.query(Invoice).order_by(Invoice.created_at.desc()).limit(100).all()
    return [
        InvoiceSummary(
            id=r.id,
            uuid=r.uuid,
            serie=r.serie,
            folio=r.folio,
            receptor_nombre=r.receptor_nombre,
            receptor_rfc=r.receptor_rfc,
            total=float(r.total),
            status=r.status,
            created_at=r.created_at.isoformat() if r.created_at else "",
            stamped_at=r.stamped_at.isoformat() if r.stamped_at else None,
        )
        for r in rows
    ]


@router.get("/invoices/{invoice_id}")
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    """Return full invoice detail."""
    r = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Factura no encontrada")

    from ..schemas.invoice import ConceptoItem
    return InvoiceDetail(
        id=r.id,
        uuid=r.uuid,
        serie=r.serie,
        folio=r.folio,
        emisor_rfc=r.emisor_rfc,
        emisor_nombre=r.emisor_nombre,
        receptor_rfc=r.receptor_rfc,
        receptor_nombre=r.receptor_nombre,
        subtotal=float(r.subtotal),
        iva=float(r.iva),
        total=float(r.total),
        forma_pago=r.forma_pago,
        metodo_pago=r.metodo_pago,
        status=r.status,
        conceptos=[
            ConceptoItem(
                clave_prod_serv=c.clave_prod_serv,
                no_identificacion=c.no_identificacion,
                cantidad=float(c.cantidad),
                clave_unidad=c.clave_unidad,
                unidad=c.unidad or "",
                descripcion=c.descripcion,
                valor_unitario=float(c.valor_unitario),
                importe=float(c.importe),
                objeto_imp=c.objeto_imp,
                iva_tasa=float(c.iva_tasa) if c.iva_tasa else 0.16,
            )
            for c in r.conceptos
        ],
        xml_stamped=r.xml_stamped,
        stamp_error=r.stamp_error,
        created_at=r.created_at.isoformat() if r.created_at else "",
        stamped_at=r.stamped_at.isoformat() if r.stamped_at else None,
    )


@router.get("/invoices/{invoice_id}/xml")
def download_xml(invoice_id: int, db: Session = Depends(get_db)):
    """Download the stamped XML file."""
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice or not invoice.uuid:
        raise HTTPException(status_code=404, detail="XML no disponible")

    xml_path = settings.GENERATED_DIR / f"{invoice.uuid}.xml"
    if not xml_path.exists() and invoice.xml_stamped:
        xml_path.write_text(invoice.xml_stamped, encoding="utf-8")

    if not xml_path.exists():
        raise HTTPException(status_code=404, detail="Archivo XML no encontrado")

    return FileResponse(
        str(xml_path),
        media_type="application/xml",
        filename=f"factura_{invoice.serie}{invoice.folio}.xml",
    )


@router.get("/invoices/{invoice_id}/pdf")
def download_pdf(invoice_id: int, db: Session = Depends(get_db)):
    """Generate and download visual invoice PDF."""
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Factura no encontrada")

    from ..services.invoice_pdf import generate_invoice_pdf
    pdf_path = settings.GENERATED_DIR / f"factura_{invoice.id}.pdf"
    generate_invoice_pdf(invoice, str(pdf_path))

    return FileResponse(
        str(pdf_path),
        media_type="application/pdf",
        filename=f"factura_{invoice.serie}{invoice.folio}.pdf",
    )


@router.post("/invoices/{invoice_id}/cancel")
def cancel_invoice(invoice_id: int, data: dict, db: Session = Depends(get_db)):
    """Cancel a stamped invoice via PAC."""
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Factura no encontrada")
    if not invoice.uuid:
        raise HTTPException(status_code=400, detail="La factura no tiene UUID para cancelar")

    from ..services.pac_client import get_pac_client
    pac_type = get_setting(db, "pac_type", "finkok")
    pac_username = get_setting(db, "pac_username", "")
    pac_password = get_setting(db, "pac_password", "")

    client = get_pac_client(pac_type, pac_username, pac_password)
    try:
        result = client.cancel(invoice.uuid, invoice.emisor_rfc, data.get("csd_password", ""))
        if result:
            invoice.status = "cancelled"
            invoice.cancelled_at = datetime.utcnow()
            invoice.cancel_status = "ok"
            db.commit()
            return {"status": "ok", "message": "Factura cancelada correctamente"}
        else:
            return {"status": "error", "message": "El PAC rechazó la cancelación"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
