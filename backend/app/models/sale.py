import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, Numeric, Integer, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import enum


class MetodoPago(str, enum.Enum):
    efectivo = "efectivo"
    tarjeta = "tarjeta"
    transferencia = "transferencia"


class EstadoVenta(str, enum.Enum):
    completada = "completada"
    anulada = "anulada"
    pendiente = "pendiente"


class Sale(Base):
    __tablename__ = "sales"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    subtotal: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    impuesto: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    total: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    metodo_pago: Mapped[MetodoPago] = mapped_column(SAEnum(MetodoPago), default=MetodoPago.efectivo)
    estado: Mapped[EstadoVenta] = mapped_column(SAEnum(EstadoVenta), default=EstadoVenta.completada)
    monto_recibido: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    vuelto: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    cliente_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("clients.id"), nullable=True)
    usuario_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    tenant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    fecha: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    tenant = relationship("Tenant", back_populates="sales")
    cliente = relationship("Client", back_populates="sales")
    usuario = relationship("User", back_populates="sales")
    detalles = relationship("SaleDetail", back_populates="venta", cascade="all, delete-orphan")
    factura = relationship("Invoice", back_populates="venta", uselist=False)


class SaleDetail(Base):
    __tablename__ = "sale_details"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    venta_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("sales.id"), nullable=False)
    producto_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)
    precio_unitario: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    subtotal: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)

    venta = relationship("Sale", back_populates="detalles")
    producto = relationship("Product", back_populates="detalles_venta")
