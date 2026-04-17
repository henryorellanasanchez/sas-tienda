import uuid
import os
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models.user import User, RolUsuario
from app.models.sale import Sale
from app.models.invoice import Invoice, EstadoFactura
from app.schemas.invoice import InvoiceOut, InvoiceSign
from app.dependencies import get_current_user, require_role
from app.services.billing import generate_invoice_xml, generate_invoice_pdf
from app.services.signature import sign_xml_with_p12
from app.config import get_settings
import shutil

router = APIRouter(prefix="/invoices", tags=["Facturación"])
settings = get_settings()


@router.post("/from-sale/{sale_id}", response_model=InvoiceOut, status_code=201)
async def create_invoice_from_sale(
    sale_id: uuid.UUID,
    current_user: User = Depends(require_role(RolUsuario.administrador, RolUsuario.supervisor)),
    db: AsyncSession = Depends(get_db),
):
    sale_result = await db.execute(
        select(Sale).where(Sale.id == sale_id, Sale.tenant_id == current_user.tenant_id)
    )
    sale = sale_result.scalar_one_or_none()
    if not sale:
        raise HTTPException(status_code=404, detail="Venta no encontrada")

    existing = await db.execute(select(Invoice).where(Invoice.venta_id == sale_id))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="La venta ya tiene una factura generada")

    # Número secuencial por tenant
    seq_result = await db.execute(
        select(func.count(Invoice.id)).where(Invoice.tenant_id == current_user.tenant_id)
    )
    secuencial = (seq_result.scalar() or 0) + 1
    numero = f"001-001-{str(secuencial).zfill(9)}"

    invoice = Invoice(
        numero=numero,
        secuencial=secuencial,
        subtotal=sale.subtotal,
        impuesto=sale.impuesto,
        total=sale.total,
        venta_id=sale_id,
        tenant_id=current_user.tenant_id,
    )
    db.add(invoice)
    await db.flush()

    # Generar XML y PDF
    try:
        xml_path = await generate_invoice_xml(invoice, sale, db, current_user.tenant_id)
        pdf_path = await generate_invoice_pdf(invoice, sale, db, current_user.tenant_id)
        invoice.xml_path = xml_path
        invoice.pdf_path = pdf_path
    except Exception as e:
        invoice.xml_path = None
        invoice.pdf_path = None

    await db.commit()
    await db.refresh(invoice)
    return invoice


@router.post("/sign", response_model=InvoiceOut)
async def sign_invoice(
    data: InvoiceSign,
    certificate_file: UploadFile = File(...),
    current_user: User = Depends(require_role(RolUsuario.administrador)),
    db: AsyncSession = Depends(get_db),
):
    """Firma un XML de factura con certificado .p12"""
    inv_result = await db.execute(
        select(Invoice).where(Invoice.id == data.invoice_id, Invoice.tenant_id == current_user.tenant_id)
    )
    invoice = inv_result.scalar_one_or_none()
    if not invoice:
        raise HTTPException(status_code=404, detail="Factura no encontrada")
    if not invoice.xml_path or not os.path.exists(invoice.xml_path):
        raise HTTPException(status_code=400, detail="XML no generado para esta factura")
    if invoice.firmada:
        raise HTTPException(status_code=400, detail="La factura ya está firmada")

    # Guardar certificado temporalmente
    cert_dir = os.path.join(settings.UPLOAD_DIR, "certs", str(current_user.tenant_id))
    os.makedirs(cert_dir, exist_ok=True)
    cert_path = os.path.join(cert_dir, f"cert_{invoice.id}.p12")
    with open(cert_path, "wb") as f:
        shutil.copyfileobj(certificate_file.file, f)

    try:
        xml_firmado_path = sign_xml_with_p12(
            xml_path=invoice.xml_path,
            p12_path=cert_path,
            password=data.certificate_password,
            output_dir=os.path.join(settings.UPLOAD_DIR, "invoices", str(current_user.tenant_id)),
        )
        invoice.xml_firmado_path = xml_firmado_path
        invoice.firmada = True
        invoice.estado = EstadoFactura.autorizada
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al firmar: {str(e)}")
    finally:
        if os.path.exists(cert_path):
            os.remove(cert_path)

    await db.commit()
    await db.refresh(invoice)
    return invoice


@router.get("/", response_model=list[InvoiceOut])
async def list_invoices(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Invoice).where(Invoice.tenant_id == current_user.tenant_id).order_by(Invoice.fecha.desc())
    )
    return result.scalars().all()


@router.get("/{invoice_id}", response_model=InvoiceOut)
async def get_invoice(
    invoice_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Invoice).where(Invoice.id == invoice_id, Invoice.tenant_id == current_user.tenant_id)
    )
    invoice = result.scalar_one_or_none()
    if not invoice:
        raise HTTPException(status_code=404, detail="Factura no encontrada")
    return invoice
