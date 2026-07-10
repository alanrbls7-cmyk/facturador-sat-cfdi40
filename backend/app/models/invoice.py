"""Invoice and InvoiceItem ORM models."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Numeric, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship

from ..database import Base


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    uuid = Column(String(36), unique=True, nullable=True)
    serie = Column(String(10), nullable=False, default="A")
    folio = Column(Integer, nullable=False)
    emisor_rfc = Column(String(13), nullable=False)
    emisor_nombre = Column(String(255), nullable=False)
    emisor_regimen = Column(String(10), nullable=False)
    receptor_rfc = Column(String(13), nullable=False)
    receptor_nombre = Column(String(255), nullable=False)
    receptor_cp = Column(String(5))
    receptor_regimen = Column(String(10), nullable=False)
    receptor_uso_cfdi = Column(String(3), nullable=False)
    subtotal = Column(Numeric(12, 2), nullable=False)
    iva = Column(Numeric(12, 2), nullable=False, default=0)
    total = Column(Numeric(12, 2), nullable=False)
    descuento = Column(Numeric(12, 2), default=0)
    moneda = Column(String(3), default="MXN")
    tipo_cambio = Column(Numeric(10, 6), default=1.0)
    forma_pago = Column(String(2), nullable=False)
    metodo_pago = Column(String(3), nullable=False)
    tipo_comprobante = Column(String(1), default="I")
    lugar_expedicion = Column(String(5), nullable=False)
    exportacion = Column(String(2), default="01")
    xml_stamped = Column(Text, nullable=True)
    status = Column(String(20), default="draft")
    pac_name = Column(String(50), nullable=True)
    stamp_error = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    stamped_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    cancel_status = Column(String(20), nullable=True)

    conceptos = relationship("InvoiceItem", back_populates="invoice", cascade="all, delete-orphan")


class InvoiceItem(Base):
    __tablename__ = "invoice_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False)
    clave_prod_serv = Column(String(8), nullable=False)
    no_identificacion = Column(String(50))
    cantidad = Column(Numeric(12, 6), nullable=False)
    clave_unidad = Column(String(3), nullable=False, default="E48")
    unidad = Column(String(50))
    descripcion = Column(Text, nullable=False)
    valor_unitario = Column(Numeric(12, 2), nullable=False)
    importe = Column(Numeric(12, 2), nullable=False)
    objeto_imp = Column(String(2), default="02")
    iva_base = Column(Numeric(12, 2))
    iva_tasa = Column(Numeric(6, 4), default=0.1600)
    iva_importe = Column(Numeric(12, 2))

    invoice = relationship("Invoice", back_populates="conceptos")
