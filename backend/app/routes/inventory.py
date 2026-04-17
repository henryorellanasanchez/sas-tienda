import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User, RolUsuario
from app.models.product import Product
from app.models.inventory import InventoryMovement, TipoMovimiento
from app.schemas.inventory import MovementCreate, MovementOut
from app.dependencies import get_current_user, require_role

router = APIRouter(prefix="/inventory", tags=["Inventario"])


@router.get("/", response_model=list[MovementOut])
async def list_movements(
    producto_id: uuid.UUID = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(InventoryMovement).where(InventoryMovement.tenant_id == current_user.tenant_id)
    if producto_id:
        stmt = stmt.where(InventoryMovement.producto_id == producto_id)
    stmt = stmt.order_by(InventoryMovement.fecha.desc())
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("/", response_model=MovementOut, status_code=201)
async def register_movement(
    data: MovementCreate,
    current_user: User = Depends(require_role(RolUsuario.administrador, RolUsuario.supervisor)),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Product).where(Product.id == data.producto_id, Product.tenant_id == current_user.tenant_id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    stock_anterior = product.stock

    if data.tipo == TipoMovimiento.entrada or data.tipo == TipoMovimiento.ajuste:
        stock_nuevo = product.stock + data.cantidad
    elif data.tipo == TipoMovimiento.salida:
        if product.stock < data.cantidad:
            raise HTTPException(status_code=400, detail="Stock insuficiente")
        stock_nuevo = product.stock - data.cantidad
    else:
        raise HTTPException(status_code=400, detail="Tipo de movimiento inválido")

    product.stock = stock_nuevo

    movement = InventoryMovement(
        producto_id=data.producto_id,
        tipo=data.tipo,
        cantidad=data.cantidad,
        stock_anterior=stock_anterior,
        stock_nuevo=stock_nuevo,
        motivo=data.motivo,
        usuario_id=current_user.id,
        tenant_id=current_user.tenant_id,
    )
    db.add(movement)
    await db.commit()
    await db.refresh(movement)
    return movement
