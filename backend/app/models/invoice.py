import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, Numeric, Integer, Text, Enum as SAEnum, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import enum


class EstadoFactura(str, enum.Enum):
    emitida = "emitida"
    autorizada = "autorizada"
    anulada = "anulada"
    pendiente = "pendiente"


class Invoice(Base):
    __tablename__ = "invoices"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    numero: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    secuencial: Mapped[int] = mapped_column(Integer, nullable=False)
    fecha: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    subtotal: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    impuesto: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    total: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    estado: Mapped[EstadoFactura] = mapped_column(SAEnum(EstadoFactura), default=EstadoFactura.emitida)
    xml_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    xml_firmado_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    pdf_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    clave_acceso: Mapped[str | None] = mapped_column(String(100), nullable=True)
    autorizacion: Mapped[str | None] = mapped_column(String(100), nullable=True)
    firmada: Mapped[bool] = mapped_column(Boolean, default=False)
    venta_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("sales.id"), nullable=False, unique=True)
    tenant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)

    venta = relationship("Sale", back_populates="factura")
