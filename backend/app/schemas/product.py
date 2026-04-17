import uuid
from datetime import datetime
from pydantic import BaseModel
from typing import Optional


class CategoryCreate(BaseModel):
    nombre: str


class CategoryOut(BaseModel):
    id: uuid.UUID
    nombre: str

    model_config = {"from_attributes": True}


class ProductCreate(BaseModel):
    nombre: str
    precio: float
    stock: int = 0
    codigo: Optional[str] = None
    codigo_barras: Optional[str] = None
    descripcion: Optional[str] = None
    stock_minimo: int = 5
    categoria_id: Optional[uuid.UUID] = None


class ProductUpdate(BaseModel):
    nombre: Optional[str] = None
    precio: Optional[float] = None
    stock: Optional[int] = None
    codigo: Optional[str] = None
    codigo_barras: Optional[str] = None
    descripcion: Optional[str] = None
    stock_minimo: Optional[int] = None
    activo: Optional[bool] = None
    categoria_id: Optional[uuid.UUID] = None


class ProductOut(BaseModel):
    id: uuid.UUID
    nombre: str
    precio: float
    stock: int
    codigo: Optional[str] = None
    codigo_barras: Optional[str] = None
    descripcion: Optional[str] = None
    imagen_url: Optional[str] = None
    stock_minimo: int
    activo: bool
    tenant_id: uuid.UUID
    categoria_id: Optional[uuid.UUID] = None
    categoria: Optional[CategoryOut] = None
    creado_en: datetime

    model_config = {"from_attributes": True}
