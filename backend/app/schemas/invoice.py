"""Pydantic schemas for invoice creation and responses."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ConceptoItem(BaseModel):
    clave_prod_serv: str = "85121606"
    no_identificacion: Optional[str] = ""
    cantidad: float = 1.0
    clave_unidad: str = "E48"
    unidad: str = "Servicio"
    descripcion: str = ""
    valor_unitario: float = 0.0
    importe: float = 0.0
    objeto_imp: str = "02"
    iva_tasa: float = 0.1600


class ClientInfo(BaseModel):
    rfc: str
    nombre: str
    codigo_postal: str
    regimen_fiscal: str
    uso_cfdi: str = "G01"


class InvoiceCreateRequest(BaseModel):
    """Full invoice creation payload from Step 3 + 4."""
    action: str = "draft"  # "draft" | "stamp"
    # Emisor (from stored settings or CSF)
    emisor_rfc: str
    emisor_nombre: str
    emisor_regimen: str
    lugar_expedicion: str
    # Receptor (client)
    receptor: ClientInfo
    # Invoice details
    serie: str = "A"
    conceptos: list[ConceptoItem] = Field(default_factory=list)
    forma_pago: str = "03"
    metodo_pago: str = "PUE"
    tipo_comprobante: str = "I"
    moneda: str = "MXN"
    tipo_cambio: float = 1.0
    # For stamp action
    csd_password: Optional[str] = None


class InvoiceSummary(BaseModel):
    """Lightweight invoice for list views."""
    id: int
    uuid: Optional[str]
    serie: str
    folio: int
    receptor_nombre: str
    receptor_rfc: str
    total: float
    status: str
    created_at: str
    stamped_at: Optional[str]


class InvoiceDetail(BaseModel):
    """Full invoice data for detail view."""
    id: int
    uuid: Optional[str]
    serie: str
    folio: int
    emisor_rfc: str
    emisor_nombre: str
    receptor_rfc: str
    receptor_nombre: str
    subtotal: float
    iva: float
    total: float
    forma_pago: str
    metodo_pago: str
    status: str
    conceptos: list[ConceptoItem]
    xml_stamped: Optional[str]
    stamp_error: Optional[str]
    created_at: str
    stamped_at: Optional[str]


class StampResult(BaseModel):
    success: bool
    uuid: Optional[str] = None
    xml: Optional[str] = None
    error: Optional[str] = None
    invoice_id: Optional[int] = None
