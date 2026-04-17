import uuid
from datetime import datetime
from pydantic import BaseModel
from typing import Optional
from app.models.invoice import EstadoFactura


class InvoiceOut(BaseModel):
    id: uuid.UUID
    numero: str
    secuencial: int
    fecha: datetime
    subtotal: float
    impuesto: float
    total: float
    estado: EstadoFactura
    firmada: bool
    xml_path: Optional[str] = None
    xml_firmado_path: Optional[str] = None
    pdf_path: Optional[str] = None
    clave_acceso: Optional[str] = None
    autorizacion: Optional[str] = None
    venta_id: uuid.UUID
    tenant_id: uuid.UUID

    model_config = {"from_attributes": True}


class InvoiceSign(BaseModel):
    invoice_id: uuid.UUID
    certificate_password: str
