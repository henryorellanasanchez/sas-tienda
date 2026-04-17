import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr
from typing import Optional


class ClientCreate(BaseModel):
    nombre: str
    cedula_ruc: Optional[str] = None
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[EmailStr] = None


class ClientUpdate(BaseModel):
    nombre: Optional[str] = None
    cedula_ruc: Optional[str] = None
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[EmailStr] = None
    activo: Optional[bool] = None


class ClientOut(BaseModel):
    id: uuid.UUID
    nombre: str
    cedula_ruc: Optional[str] = None
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    activo: bool
    tenant_id: uuid.UUID
    creado_en: datetime

    model_config = {"from_attributes": True}
