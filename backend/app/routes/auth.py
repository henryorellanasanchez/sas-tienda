import uuid
import secrets
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.tenant import Tenant
from app.schemas.user import UserCreate, UserLogin, Token, TokenRefresh, PasswordReset, PasswordResetConfirm
from app.schemas.tenant import TenantCreate, TenantOut
from app.services.auth import (
    hash_password, authenticate_user, create_access_token,
    create_refresh_token, decode_token, get_user_by_email
)
from app.dependencies import get_current_user
from jose import JWTError

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/register", response_model=TenantOut, status_code=201)
async def register_tenant(
    tenant_data: TenantCreate,
    admin_data: UserCreate,
    db: AsyncSession = Depends(get_db),
):
    """Registra una nueva empresa con su usuario administrador."""
    existing = await db.execute(select(Tenant).where(Tenant.ruc == tenant_data.ruc))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Ya existe una empresa con ese RUC")

    tenant = Tenant(**tenant_data.model_dump())
    db.add(tenant)
    await db.flush()

    user = User(
        nombre=admin_data.nombre,
        email=admin_data.email,
        password_hash=hash_password(admin_data.password),
        rol="administrador",
        tenant_id=tenant.id,
    )
    db.add(user)
    await db.commit()
    await db.refresh(tenant)
    return tenant


@router.post("/login", response_model=Token)
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    """Login con email y contraseña."""
    user = await authenticate_user(db, data.email, data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas"
        )
    access_token = create_access_token({"sub": str(user.id), "tenant_id": str(user.tenant_id)})
    refresh_token = create_refresh_token({"sub": str(user.id), "tenant_id": str(user.tenant_id)})
    return Token(access_token=access_token, refresh_token=refresh_token)


@router.post("/refresh", response_model=Token)
async def refresh_token(data: TokenRefresh, db: AsyncSession = Depends(get_db)):
    try:
        payload = decode_token(data.refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Token inválido")
        user_id = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")

    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    user = result.scalar_one_or_none()
    if not user or not user.activo:
        raise HTTPException(status_code=401, detail="Usuario no encontrado")

    access_token = create_access_token({"sub": str(user.id), "tenant_id": str(user.tenant_id)})
    new_refresh = create_refresh_token({"sub": str(user.id), "tenant_id": str(user.tenant_id)})
    return Token(access_token=access_token, refresh_token=new_refresh)


@router.post("/password-reset/request")
async def request_password_reset(data: PasswordReset, db: AsyncSession = Depends(get_db)):
    """Solicita restablecimiento de contraseña (en producción enviar email)."""
    # En producción: enviar email con token
    return {"message": "Si el email existe, recibirás instrucciones para restablecer tu contraseña"}


@router.post("/password-reset/confirm")
async def confirm_password_reset(data: PasswordResetConfirm, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.reset_token == data.token))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=400, detail="Token inválido o expirado")
    user.password_hash = hash_password(data.new_password)
    user.reset_token = None
    await db.commit()
    return {"message": "Contraseña restablecida correctamente"}


@router.get("/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": str(current_user.id),
        "nombre": current_user.nombre,
        "email": current_user.email,
        "rol": current_user.rol,
        "tenant_id": str(current_user.tenant_id),
    }
