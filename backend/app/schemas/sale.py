import uuid
from datetime import datetime
from pydantic import BaseModel
from typing import Optional, List
from app.models.sale import MetodoPago, EstadoVenta


class SaleDetailCreate(BaseModel):
    producto_id: uuid.UUID
    cantidad: int
    precio_unitario: float


class SaleDetailOut(BaseModel):
    id: uuid.UUID
    producto_id: uuid.UUID
    cantidad: int
    precio_unitario: float
    subtotal: float

    model_config = {"from_attributes": True}


class SaleCreate(BaseModel):
    cliente_id: Optional[uuid.UUID] = None
    metodo_pago: MetodoPago = MetodoPago.efectivo
    monto_recibido: Optional[float] = None
    detalles: List[SaleDetailCreate]


class SaleOut(BaseModel):
    id: uuid.UUID
    subtotal: float
    impuesto: float
    total: float
    metodo_pago: MetodoPago
    estado: EstadoVenta
    monto_recibido: Optional[float] = None
    vuelto: Optional[float] = None
    cliente_id: Optional[uuid.UUID] = None
    usuario_id: uuid.UUID
    tenant_id: uuid.UUID
    fecha: datetime
    detalles: List[SaleDetailOut] = []

    model_config = {"from_attributes": True}
