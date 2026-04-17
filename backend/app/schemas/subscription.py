import uuid
from datetime import datetime, date
from pydantic import BaseModel
from typing import Optional
from app.models.subscription import NombrePlan, EstadoSuscripcion


class PlanOut(BaseModel):
    id: uuid.UUID
    nombre: NombrePlan
    max_usuarios: int
    max_productos: int
    acceso_reportes: bool
    acceso_firma: bool
    precio_mensual: float
    descripcion: Optional[str] = None

    model_config = {"from_attributes": True}


class SubscriptionCreate(BaseModel):
    plan_id: uuid.UUID
    fecha_fin: Optional[date] = None


class SubscriptionOut(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    plan_id: uuid.UUID
    estado: EstadoSuscripcion
    fecha_inicio: date
    fecha_fin: Optional[date] = None
    creado_en: datetime
    plan: Optional[PlanOut] = None

    model_config = {"from_attributes": True}
