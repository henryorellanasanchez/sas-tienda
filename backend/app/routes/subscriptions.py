import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User, RolUsuario
from app.models.subscription import Plan, Subscription, EstadoSuscripcion
from app.schemas.subscription import PlanOut, SubscriptionCreate, SubscriptionOut
from app.dependencies import get_current_user, require_role

router = APIRouter(prefix="/subscriptions", tags=["Suscripciones"])


@router.get("/plans", response_model=list[PlanOut])
async def list_plans(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Plan))
    return result.scalars().all()


@router.get("/my", response_model=SubscriptionOut)
async def get_my_subscription(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Subscription)
        .where(
            Subscription.tenant_id == current_user.tenant_id,
            Subscription.estado == EstadoSuscripcion.activa,
        )
        .order_by(Subscription.creado_en.desc())
    )
    sub = result.scalar_one_or_none()
    if not sub:
        raise HTTPException(status_code=404, detail="No hay suscripción activa")
    return sub


@router.post("/", response_model=SubscriptionOut, status_code=201)
async def create_subscription(
    data: SubscriptionCreate,
    current_user: User = Depends(require_role(RolUsuario.administrador)),
    db: AsyncSession = Depends(get_db),
):
    plan_result = await db.execute(select(Plan).where(Plan.id == data.plan_id))
    plan = plan_result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan no encontrado")

    # Desactivar suscripción anterior
    prev_result = await db.execute(
        select(Subscription).where(
            Subscription.tenant_id == current_user.tenant_id,
            Subscription.estado == EstadoSuscripcion.activa,
        )
    )
    for prev in prev_result.scalars().all():
        prev.estado = EstadoSuscripcion.cancelada

    sub = Subscription(
        tenant_id=current_user.tenant_id,
        plan_id=data.plan_id,
        fecha_fin=data.fecha_fin,
    )
    db.add(sub)
    await db.commit()
    await db.refresh(sub)
    return sub
