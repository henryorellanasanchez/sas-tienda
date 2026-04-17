import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr
from typing import Optional


class TenantCreate(BaseModel):
    nombre: str
    ruc: str
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[EmailStr] = None
    moneda: str = "USD"
    impuesto_porcentaje: float = 12.0


class TenantUpdate(BaseModel):
    nombre: Optional[str] = None
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[EmailStr] = None
    moneda: Optional[str] = None
    impuesto_porcentaje: Optional[float] = None
    logo_url: Optional[str] = None


class TenantOut(BaseModel):
    id: uuid.UUID
    nombre: str
    ruc: str
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    logo_url: Optional[str] = None
    moneda: str
    impuesto_porcentaje: float
    activo: bool
    creado_en: datetime

    model_config = {"from_attributes": True}
