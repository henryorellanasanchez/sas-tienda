import uuid
import os
from datetime import datetime
from lxml import etree
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.config import get_settings
from app.models.tenant import Tenant
from app.models.client import Client
from app.models.sale import Sale, SaleDetail
from app.models.product import Product
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import io

settings = get_settings()


async def _get_tenant(tenant_id: uuid.UUID, db: AsyncSession) -> Tenant:
    result = await db.execute(select(Tenant).where(Tenant.id == tenant_id))
    return result.scalar_one_or_none()


async def _get_sale_details(sale_id: uuid.UUID, db: AsyncSession):
    result = await db.execute(
        select(SaleDetail, Product)
        .join(Product, SaleDetail.producto_id == Product.id)
        .where(SaleDetail.venta_id == sale_id)
    )
    return result.all()


async def generate_invoice_xml(invoice, sale, db: AsyncSession, tenant_id: uuid.UUID) -> str:
    """Genera XML de factura compatible con SRI Ecuador."""
    tenant = await _get_tenant(tenant_id, db)
    details = await _get_sale_details(sale.id, db)

    client = None
    if sale.cliente_id:
        c_result = await db.execute(select(Client).where(Client.id == sale.cliente_id))
        client = c_result.scalar_one_or_none()

    ns = "http://www.sri.gob.ec/comprobante-electronico/sig/1.0.0"
    root = etree.Element("factura", id="comprobante", version="1.0.0")

    # Información tributaria
    info_tributaria = etree.SubElement(root, "infoTributaria")
    etree.SubElement(info_tributaria, "ambiente").text = "1"  # 1=pruebas, 2=producción
    etree.SubElement(info_tributaria, "tipoEmision").text = "1"
    etree.SubElement(info_tributaria, "razonSocial").text = tenant.nombre if tenant else "EMPRESA"
    etree.SubElement(info_tributaria, "ruc").text = tenant.ruc if tenant else "9999999999999"
    etree.SubElement(info_tributaria, "codDoc").text = "01"
    etree.SubElement(info_tributaria, "estab").text = "001"
    etree.SubElement(info_tributaria, "ptoEmi").text = "001"
    etree.SubElement(info_tributaria, "secuencial").text = str(invoice.secuencial).zfill(9)
    etree.SubElement(info_tributaria, "dirMatriz").text = tenant.direccion or "Sin dirección"

    # Información de la factura
    info_factura = etree.SubElement(root, "infoFactura")
    etree.SubElement(info_factura, "fechaEmision").text = invoice.fecha.strftime("%d/%m/%Y")
    etree.SubElement(info_factura, "tipoIdentificacionComprador").text = "05" if (client and client.cedula_ruc and len(client.cedula_ruc) == 10) else "04"
    etree.SubElement(info_factura, "razonSocialComprador").text = client.nombre if client else "CONSUMIDOR FINAL"
    etree.SubElement(info_factura, "identificacionComprador").text = (client.cedula_ruc if client and client.cedula_ruc else "9999999999999")
    etree.SubElement(info_factura, "totalSinImpuestos").text = f"{float(invoice.subtotal):.2f}"
    etree.SubElement(info_factura, "totalDescuento").text = "0.00"

    total_con_impuestos = etree.SubElement(info_factura, "totalConImpuestos")
    total_impuesto = etree.SubElement(total_con_impuestos, "totalImpuesto")
    etree.SubElement(total_impuesto, "codigo").text = "2"
    etree.SubElement(total_impuesto, "codigoPorcentaje").text = "2"
    etree.SubElement(total_impuesto, "baseImponible").text = f"{float(invoice.subtotal):.2f}"
    etree.SubElement(total_impuesto, "valor").text = f"{float(invoice.impuesto):.2f}"

    etree.SubElement(info_factura, "propina").text = "0.00"
    etree.SubElement(info_factura, "importeTotal").text = f"{float(invoice.total):.2f}"
    etree.SubElement(info_factura, "moneda").text = tenant.moneda if tenant else "DOLAR"

    # Detalles
    detalles_elem = etree.SubElement(root, "detalles")
    for sale_detail, product in details:
        detalle = etree.SubElement(detalles_elem, "detalle")
        etree.SubElement(detalle, "codigoPrincipal").text = product.codigo or str(product.id)[:8]
        etree.SubElement(detalle, "descripcion").text = product.nombre
        etree.SubElement(detalle, "cantidad").text = str(sale_detail.cantidad)
        etree.SubElement(detalle, "precioUnitario").text = f"{float(sale_detail.precio_unitario):.2f}"
        etree.SubElement(detalle, "descuento").text = "0.00"
        etree.SubElement(detalle, "precioTotalSinImpuesto").text = f"{float(sale_detail.subtotal):.2f}"
        impuestos = etree.SubElement(detalle, "impuestos")
        imp = etree.SubElement(impuestos, "impuesto")
        etree.SubElement(imp, "codigo").text = "2"
        etree.SubElement(imp, "codigoPorcentaje").text = "2"
        etree.SubElement(imp, "tarifa").text = f"{tenant.impuesto_porcentaje:.0f}" if tenant else "12"
        etree.SubElement(imp, "baseImponible").text = f"{float(sale_detail.subtotal):.2f}"
        etree.SubElement(imp, "valor").text = f"{float(sale_detail.subtotal) * (tenant.impuesto_porcentaje / 100):.2f}" if tenant else "0.00"

    # Guardar XML
    output_dir = os.path.join(settings.UPLOAD_DIR, "invoices", str(tenant_id))
    os.makedirs(output_dir, exist_ok=True)
    xml_path = os.path.join(output_dir, f"factura_{invoice.secuencial}.xml")

    tree = etree.ElementTree(root)
    tree.write(xml_path, xml_declaration=True, encoding="UTF-8", pretty_print=True)
    return xml_path


async def generate_invoice_pdf(invoice, sale, db: AsyncSession, tenant_id: uuid.UUID) -> str:
    """Genera PDF de la factura."""
    tenant = await _get_tenant(tenant_id, db)
    details = await _get_sale_details(sale.id, db)

    client = None
    if sale.cliente_id:
        c_result = await db.execute(select(Client).where(Client.id == sale.cliente_id))
        client = c_result.scalar_one_or_none()

    output_dir = os.path.join(settings.UPLOAD_DIR, "invoices", str(tenant_id))
    os.makedirs(output_dir, exist_ok=True)
    pdf_path = os.path.join(output_dir, f"factura_{invoice.secuencial}.pdf")

    doc = SimpleDocTemplate(pdf_path, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Encabezado
    story.append(Paragraph(f"<b>{tenant.nombre if tenant else 'EMPRESA'}</b>", styles["Title"]))
    story.append(Paragraph(f"RUC: {tenant.ruc if tenant else '-'}", styles["Normal"]))
    story.append(Paragraph(f"Dirección: {tenant.direccion or '-'}", styles["Normal"]))
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph(f"<b>FACTURA N°: {invoice.numero}</b>", styles["Heading2"]))
    story.append(Paragraph(f"Fecha: {invoice.fecha.strftime('%d/%m/%Y %H:%M')}", styles["Normal"]))
    story.append(Spacer(1, 0.3 * cm))

    # Cliente
    story.append(Paragraph(f"<b>Cliente:</b> {client.nombre if client else 'CONSUMIDOR FINAL'}", styles["Normal"]))
    if client and client.cedula_ruc:
        story.append(Paragraph(f"<b>Cédula/RUC:</b> {client.cedula_ruc}", styles["Normal"]))
    story.append(Spacer(1, 0.5 * cm))

    # Tabla de detalles
    data = [["Código", "Descripción", "Cant.", "P. Unit.", "Subtotal"]]
    for sale_detail, product in details:
        data.append([
            product.codigo or "-",
            product.nombre,
            str(sale_detail.cantidad),
            f"${float(sale_detail.precio_unitario):.2f}",
            f"${float(sale_detail.subtotal):.2f}",
        ])

    table = Table(data, colWidths=[3 * cm, 9 * cm, 2 * cm, 3 * cm, 3 * cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a73e8")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8f9fa")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.5 * cm))

    # Totales
    totales = [
        ["Subtotal:", f"${float(invoice.subtotal):.2f}"],
        [f"IVA ({tenant.impuesto_porcentaje:.0f}%):" if tenant else "IVA:", f"${float(invoice.impuesto):.2f}"],
        ["TOTAL:", f"${float(invoice.total):.2f}"],
    ]
    t_table = Table(totales, colWidths=[15 * cm, 5 * cm])
    t_table.setStyle(TableStyle([
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("FONTNAME", (0, 2), (-1, 2), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("LINEABOVE", (0, 2), (-1, 2), 1, colors.black),
    ]))
    story.append(t_table)

    doc.build(story)
    return pdf_path
