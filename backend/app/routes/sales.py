import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models.user import User
from app.models.product import Product
from app.models.sale import Sale, SaleDetail
from app.models.inventory import InventoryMovement, TipoMovimiento
from app.models.tenant import Tenant
from app.schemas.sale import SaleCreate, SaleOut
from app.dependencies import get_current_user

router = APIRouter(prefix="/sales", tags=["Punto de Venta"])


@router.post("/", response_model=SaleOut, status_code=201)
async def create_sale(
    data: SaleCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Procesa una venta y descuenta el stock automáticamente."""
    tenant_result = await db.execute(select(Tenant).where(Tenant.id == current_user.tenant_id))
    tenant = tenant_result.scalar_one_or_none()

    subtotal = 0.0
    detalles_a_guardar = []
    productos_a_actualizar = []

    for item in data.detalles:
        prod_result = await db.execute(
            select(Product).where(
                Product.id == item.producto_id,
                Product.tenant_id == current_user.tenant_id,
                Product.activo == True,
            )
        )
        product = prod_result.scalar_one_or_none()
        if not product:
            raise HTTPException(status_code=404, detail=f"Producto {item.producto_id} no encontrado")
        if product.stock < item.cantidad:
            raise HTTPException(status_code=400, detail=f"Stock insuficiente para '{product.nombre}'")

        item_subtotal = float(item.precio_unitario) * item.cantidad
        subtotal += item_subtotal

        detalle = SaleDetail(
            producto_id=item.producto_id,
            cantidad=item.cantidad,
            precio_unitario=item.precio_unitario,
            subtotal=item_subtotal,
        )
        detalles_a_guardar.append(detalle)
        productos_a_actualizar.append((product, item.cantidad))

    impuesto_porcentaje = float(tenant.impuesto_porcentaje) if tenant else 12.0
    impuesto = round(subtotal * impuesto_porcentaje / 100, 2)
    total = round(subtotal + impuesto, 2)

    vuelto = None
    if data.monto_recibido is not None:
        if data.monto_recibido < total:
            raise HTTPException(status_code=400, detail="Monto recibido insuficiente")
        vuelto = round(data.monto_recibido - total, 2)

    sale = Sale(
        subtotal=subtotal,
        impuesto=impuesto,
        total=total,
        metodo_pago=data.metodo_pago,
        monto_recibido=data.monto_recibido,
        vuelto=vuelto,
        cliente_id=data.cliente_id,
        usuario_id=current_user.id,
        tenant_id=current_user.tenant_id,
    )
    db.add(sale)
    await db.flush()

    for detalle in detalles_a_guardar:
        detalle.venta_id = sale.id
        db.add(detalle)

    for product, cantidad in productos_a_actualizar:
        stock_anterior = product.stock
        product.stock -= cantidad
        movement = InventoryMovement(
            producto_id=product.id,
            tipo=TipoMovimiento.salida,
            cantidad=cantidad,
            stock_anterior=stock_anterior,
            stock_nuevo=product.stock,
            motivo=f"Venta #{sale.id}",
            usuario_id=current_user.id,
            tenant_id=current_user.tenant_id,
        )
        db.add(movement)

    await db.commit()
    await db.refresh(sale)
    return sale


@router.get("/", response_model=list[SaleOut])
async def list_sales(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Sale).where(Sale.tenant_id == current_user.tenant_id).order_by(Sale.fecha.desc())
    )
    return result.scalars().all()


@router.get("/{sale_id}", response_model=SaleOut)
async def get_sale(
    sale_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Sale).where(Sale.id == sale_id, Sale.tenant_id == current_user.tenant_id)
    )
    sale = result.scalar_one_or_none()
    if not sale:
        raise HTTPException(status_code=404, detail="Venta no encontrada")
    return sale
