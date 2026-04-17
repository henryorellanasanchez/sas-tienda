import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models.user import User
from app.models.sale import Sale, SaleDetail
from app.models.product import Product
from app.dependencies import get_current_user, require_role
from app.models.user import RolUsuario
from fastapi.responses import StreamingResponse
import io

router = APIRouter(prefix="/reports", tags=["Reportes"])


@router.get("/sales/daily")
async def sales_daily(
    fecha: str = Query(None, description="Fecha YYYY-MM-DD, por defecto hoy"),
    current_user: User = Depends(require_role(RolUsuario.administrador, RolUsuario.supervisor)),
    db: AsyncSession = Depends(get_db),
):
    if fecha:
        dia = datetime.strptime(fecha, "%Y-%m-%d").date()
    else:
        dia = datetime.utcnow().date()

    result = await db.execute(
        select(Sale).where(
            Sale.tenant_id == current_user.tenant_id,
            func.date(Sale.fecha) == dia,
            Sale.estado == "completada",
        )
    )
    sales = result.scalars().all()
    total = sum(float(s.total) for s in sales)
    return {
        "fecha": str(dia),
        "cantidad_ventas": len(sales),
        "total": round(total, 2),
        "ventas": [{"id": str(s.id), "total": float(s.total), "fecha": s.fecha.isoformat()} for s in sales],
    }


@router.get("/sales/monthly")
async def sales_monthly(
    year: int = Query(None),
    month: int = Query(None),
    current_user: User = Depends(require_role(RolUsuario.administrador, RolUsuario.supervisor)),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.utcnow()
    year = year or now.year
    month = month or now.month

    result = await db.execute(
        select(Sale).where(
            Sale.tenant_id == current_user.tenant_id,
            func.extract("year", Sale.fecha) == year,
            func.extract("month", Sale.fecha) == month,
            Sale.estado == "completada",
        )
    )
    sales = result.scalars().all()
    total = sum(float(s.total) for s in sales)
    return {
        "año": year,
        "mes": month,
        "cantidad_ventas": len(sales),
        "total": round(total, 2),
    }


@router.get("/products/top-selling")
async def top_selling_products(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(require_role(RolUsuario.administrador, RolUsuario.supervisor)),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(
            SaleDetail.producto_id,
            Product.nombre,
            func.sum(SaleDetail.cantidad).label("total_vendido"),
            func.sum(SaleDetail.subtotal).label("ingresos"),
        )
        .join(Product, SaleDetail.producto_id == Product.id)
        .join(Sale, SaleDetail.venta_id == Sale.id)
        .where(Sale.tenant_id == current_user.tenant_id, Sale.estado == "completada")
        .group_by(SaleDetail.producto_id, Product.nombre)
        .order_by(func.sum(SaleDetail.cantidad).desc())
        .limit(limit)
    )
    rows = result.all()
    return [
        {
            "producto_id": str(r.producto_id),
            "nombre": r.nombre,
            "total_vendido": int(r.total_vendido),
            "ingresos": round(float(r.ingresos), 2),
        }
        for r in rows
    ]


@router.get("/sales/by-period")
async def sales_by_period(
    desde: str = Query(..., description="Fecha inicio YYYY-MM-DD"),
    hasta: str = Query(..., description="Fecha fin YYYY-MM-DD"),
    current_user: User = Depends(require_role(RolUsuario.administrador, RolUsuario.supervisor)),
    db: AsyncSession = Depends(get_db),
):
    fecha_inicio = datetime.strptime(desde, "%Y-%m-%d")
    fecha_fin = datetime.strptime(hasta, "%Y-%m-%d").replace(hour=23, minute=59, second=59)

    result = await db.execute(
        select(Sale).where(
            Sale.tenant_id == current_user.tenant_id,
            Sale.fecha >= fecha_inicio,
            Sale.fecha <= fecha_fin,
            Sale.estado == "completada",
        ).order_by(Sale.fecha.desc())
    )
    sales = result.scalars().all()
    total = sum(float(s.total) for s in sales)
    return {
        "desde": desde,
        "hasta": hasta,
        "cantidad_ventas": len(sales),
        "total_ingresos": round(total, 2),
        "ventas": [
            {"id": str(s.id), "fecha": s.fecha.isoformat(), "total": float(s.total), "metodo_pago": s.metodo_pago}
            for s in sales
        ],
    }


@router.get("/sales/export-csv")
async def export_sales_csv(
    desde: str = Query(...),
    hasta: str = Query(...),
    current_user: User = Depends(require_role(RolUsuario.administrador, RolUsuario.supervisor)),
    db: AsyncSession = Depends(get_db),
):
    fecha_inicio = datetime.strptime(desde, "%Y-%m-%d")
    fecha_fin = datetime.strptime(hasta, "%Y-%m-%d").replace(hour=23, minute=59, second=59)

    result = await db.execute(
        select(Sale).where(
            Sale.tenant_id == current_user.tenant_id,
            Sale.fecha >= fecha_inicio,
            Sale.fecha <= fecha_fin,
        ).order_by(Sale.fecha.desc())
    )
    sales = result.scalars().all()

    output = io.StringIO()
    output.write("ID,Fecha,Total,Impuesto,Metodo Pago,Estado\n")
    for s in sales:
        output.write(f"{s.id},{s.fecha.isoformat()},{s.total},{s.impuesto},{s.metodo_pago},{s.estado}\n")

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=ventas_{desde}_{hasta}.csv"},
    )
