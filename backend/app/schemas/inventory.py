import uuid
from datetime import datetime
from pydantic import BaseModel
from typing import Optional
from app.models.inventory import TipoMovimiento


class MovementCreate(BaseModel):
    producto_id: uuid.UUID
    tipo: TipoMovimiento
    cantidad: int
    motivo: Optional[str] = None


class MovementOut(BaseModel):
    id: uuid.UUID
    producto_id: uuid.UUID
    tipo: TipoMovimiento
    cantidad: int
    stock_anterior: int
    stock_nuevo: int
    motivo: Optional[str] = None
    usuario_id: Optional[uuid.UUID] = None
    tenant_id: uuid.UUID
    fecha: datetime

    model_config = {"from_attributes": True}
