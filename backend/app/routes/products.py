import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from app.database import get_db
from app.models.user import User, RolUsuario
from app.models.product import Product, Category
from app.schemas.product import ProductCreate, ProductUpdate, ProductOut, CategoryCreate, CategoryOut
from app.dependencies import get_current_user, require_role
import shutil, os
from app.config import get_settings

router = APIRouter(prefix="/products", tags=["Productos"])
settings = get_settings()


# --- Categorías ---
@router.get("/categories", response_model=list[CategoryOut])
async def list_categories(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Category).where(Category.tenant_id == current_user.tenant_id)
    )
    return result.scalars().all()


@router.post("/categories", response_model=CategoryOut, status_code=201)
async def create_category(
    data: CategoryCreate,
    current_user: User = Depends(require_role(RolUsuario.administrador, RolUsuario.supervisor)),
    db: AsyncSession = Depends(get_db),
):
    cat = Category(nombre=data.nombre, tenant_id=current_user.tenant_id)
    db.add(cat)
    await db.commit()
    await db.refresh(cat)
    return cat


# --- Productos ---
@router.get("/", response_model=list[ProductOut])
async def list_products(
    q: str = Query(None, description="Buscar por nombre o código"),
    categoria_id: uuid.UUID = Query(None),
    solo_activos: bool = Query(True),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Product).where(Product.tenant_id == current_user.tenant_id)
    if solo_activos:
        stmt = stmt.where(Product.activo == True)
    if q:
        stmt = stmt.where(or_(Product.nombre.ilike(f"%{q}%"), Product.codigo.ilike(f"%{q}%")))
    if categoria_id:
        stmt = stmt.where(Product.categoria_id == categoria_id)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("/", response_model=ProductOut, status_code=201)
async def create_product(
    data: ProductCreate,
    current_user: User = Depends(require_role(RolUsuario.administrador, RolUsuario.supervisor)),
    db: AsyncSession = Depends(get_db),
):
    product = Product(**data.model_dump(), tenant_id=current_user.tenant_id)
    db.add(product)
    await db.commit()
    await db.refresh(product)
    return product


@router.get("/low-stock", response_model=list[ProductOut])
async def low_stock_alert(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Product).where(
            Product.tenant_id == current_user.tenant_id,
            Product.activo == True,
            Product.stock <= Product.stock_minimo,
        )
    )
    return result.scalars().all()


@router.get("/{product_id}", response_model=ProductOut)
async def get_product(
    product_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Product).where(Product.id == product_id, Product.tenant_id == current_user.tenant_id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return product


@router.put("/{product_id}", response_model=ProductOut)
async def update_product(
    product_id: uuid.UUID,
    data: ProductUpdate,
    current_user: User = Depends(require_role(RolUsuario.administrador, RolUsuario.supervisor)),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Product).where(Product.id == product_id, Product.tenant_id == current_user.tenant_id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(product, field, value)
    await db.commit()
    await db.refresh(product)
    return product


@router.delete("/{product_id}", status_code=204)
async def delete_product(
    product_id: uuid.UUID,
    current_user: User = Depends(require_role(RolUsuario.administrador)),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Product).where(Product.id == product_id, Product.tenant_id == current_user.tenant_id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    product.activo = False  # Soft delete
    await db.commit()


@router.post("/{product_id}/imagen")
async def upload_product_image(
    product_id: uuid.UUID,
    file: UploadFile = File(...),
    current_user: User = Depends(require_role(RolUsuario.administrador, RolUsuario.supervisor)),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Product).where(Product.id == product_id, Product.tenant_id == current_user.tenant_id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    # Validar tipo de archivo
    if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(status_code=400, detail="Tipo de archivo no permitido")

    upload_dir = os.path.join(settings.UPLOAD_DIR, "products", str(current_user.tenant_id))
    os.makedirs(upload_dir, exist_ok=True)
    ext = file.filename.rsplit(".", 1)[-1] if "." in file.filename else "jpg"
    filename = f"{product_id}.{ext}"
    filepath = os.path.join(upload_dir, filename)

    with open(filepath, "wb") as f:
        shutil.copyfileobj(file.file, f)

    product.imagen_url = f"/uploads/products/{current_user.tenant_id}/{filename}"
    await db.commit()
    return {"imagen_url": product.imagen_url}
