import uuid
from datetime import datetime, date
from sqlalchemy import String, DateTime, ForeignKey, Integer, Boolean, Date, Text, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
import enum


class NombrePlan(str, enum.Enum):
    basico = "basico"
    profesional = "profesional"
    premium = "premium"


class EstadoSuscripcion(str, enum.Enum):
    activa = "activa"
    vencida = "vencida"
    cancelada = "cancelada"


class Plan(Base):
    __tablename__ = "plans"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nombre: Mapped[NombrePlan] = mapped_column(SAEnum(NombrePlan), unique=True, nullable=False)
    max_usuarios: Mapped[int] = mapped_column(Integer, default=2)
    max_productos: Mapped[int] = mapped_column(Integer, default=100)
    acceso_reportes: Mapped[bool] = mapped_column(Boolean, default=False)
    acceso_firma: Mapped[bool] = mapped_column(Boolean, default=False)
    precio_mensual: Mapped[float] = mapped_column(default=0.0)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)

    subscriptions = relationship("Subscription", back_populates="plan")


class Subscription(Base):
    __tablename__ = "subscriptions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    plan_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("plans.id"), nullable=False)
    estado: Mapped[EstadoSuscripcion] = mapped_column(SAEnum(EstadoSuscripcion), default=EstadoSuscripcion.activa)
    fecha_inicio: Mapped[date] = mapped_column(Date, default=date.today)
    fecha_fin: Mapped[date | None] = mapped_column(Date, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    tenant = relationship("Tenant", back_populates="subscriptions")
    plan = relationship("Plan", back_populates="subscriptions")
