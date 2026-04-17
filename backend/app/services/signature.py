"""
Servicio de firma electrónica XAdES-BES compatible con SRI Ecuador.
Utiliza certificado .p12 para firmar documentos XML.
"""
import os
import base64
import hashlib
import uuid
from datetime import datetime, timezone
from pathlib import Path
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.x509 import load_der_x509_certificate
from lxml import etree


# Namespaces XML para firma
DS_NS = "http://www.w3.org/2000/09/xmldsig#"
XADES_NS = "http://uri.etsi.org/01903/v1.3.2#"
EC_NS = "http://www.sri.gob.ec/comprobante-electronico/sig/1.0.0"


def _sha1_b64(data: bytes) -> str:
    return base64.b64encode(hashlib.sha1(data).digest()).decode()


def _sha256_b64(data: bytes) -> str:
    return base64.b64encode(hashlib.sha256(data).digest()).decode()


def _canonicalize(element: etree._Element) -> bytes:
    """Canonicaliza un elemento XML (C14N)."""
    output = io.BytesIO()
    element.getroottree().write_c14n(output, exclusive=False, with_comments=False, element=element)
    return output.getvalue()


def sign_xml_with_p12(
    xml_path: str,
    p12_path: str,
    password: str,
    output_dir: str,
) -> str:
    """
    Firma un XML con certificado .p12 usando XAdES-BES.
    Retorna la ruta del XML firmado.
    """
    import io

    # Cargar XML
    with open(xml_path, "rb") as f:
        xml_content = f.read()

    tree = etree.fromstring(xml_content)

    # Cargar certificado .p12
    with open(p12_path, "rb") as f:
        p12_data = f.read()

    private_key, certificate, chain = pkcs12.load_key_and_certificates(
        p12_data, password.encode("utf-8") if password else None
    )

    # Serializar certificado DER → base64
    cert_der = certificate.public_bytes(serialization.Encoding.DER)
    cert_b64 = base64.b64encode(cert_der).decode()
    cert_digest = _sha1_b64(cert_der)

    # ID único para la firma
    sig_id = f"Signature-{uuid.uuid4().hex[:8]}"
    signed_props_id = f"SignedProperties-{uuid.uuid4().hex[:8]}"
    key_info_id = f"KeyInfo-{uuid.uuid4().hex[:8]}"
    ref_id = f"Reference-{uuid.uuid4().hex[:8]}"

    # Canonicalizar el documento
    doc_bytes = etree.tostring(tree, method="c14n", exclusive=False, with_comments=False)
    doc_digest = _sha256_b64(doc_bytes)

    # Construir estructura de firma
    signature = etree.SubElement(tree, etree.QName(DS_NS, "Signature"), attrib={"Id": sig_id})
    signature.set("xmlns:ds", DS_NS)

    signed_info = etree.SubElement(signature, etree.QName(DS_NS, "SignedInfo"))
    c14n_method = etree.SubElement(signed_info, etree.QName(DS_NS, "CanonicalizationMethod"))
    c14n_method.set("Algorithm", "http://www.w3.org/TR/2001/REC-xml-c14n-20010315")
    sig_method = etree.SubElement(signed_info, etree.QName(DS_NS, "SignatureMethod"))
    sig_method.set("Algorithm", "http://www.w3.org/2001/04/xmldsig-more#rsa-sha256")

    # Referencia al documento
    ref = etree.SubElement(signed_info, etree.QName(DS_NS, "Reference"), attrib={"Id": ref_id, "URI": ""})
    transforms = etree.SubElement(ref, etree.QName(DS_NS, "Transforms"))
    transform = etree.SubElement(transforms, etree.QName(DS_NS, "Transform"))
    transform.set("Algorithm", "http://www.w3.org/2000/09/xmldsig#enveloped-signature")
    digest_method = etree.SubElement(ref, etree.QName(DS_NS, "DigestMethod"))
    digest_method.set("Algorithm", "http://www.w3.org/2001/04/xmlenc#sha256")
    digest_value = etree.SubElement(ref, etree.QName(DS_NS, "DigestValue"))
    digest_value.text = doc_digest

    # Firmar el SignedInfo
    signed_info_bytes = etree.tostring(signed_info, method="c14n", exclusive=False, with_comments=False)
    signature_bytes = private_key.sign(signed_info_bytes, padding.PKCS1v15(), hashes.SHA256())
    sig_value_b64 = base64.b64encode(signature_bytes).decode()

    sig_value_elem = etree.SubElement(signature, etree.QName(DS_NS, "SignatureValue"))
    sig_value_elem.text = sig_value_b64

    # KeyInfo
    key_info = etree.SubElement(signature, etree.QName(DS_NS, "KeyInfo"), attrib={"Id": key_info_id})
    x509_data = etree.SubElement(key_info, etree.QName(DS_NS, "X509Data"))
    x509_cert = etree.SubElement(x509_data, etree.QName(DS_NS, "X509Certificate"))
    x509_cert.text = cert_b64

    # QualifyingProperties (XAdES)
    object_elem = etree.SubElement(signature, etree.QName(DS_NS, "Object"))
    qualifying = etree.SubElement(object_elem, etree.QName(XADES_NS, "QualifyingProperties"))
    qualifying.set("xmlns:xades", XADES_NS)
    qualifying.set("Target", f"#{sig_id}")

    signed_props = etree.SubElement(qualifying, etree.QName(XADES_NS, "SignedProperties"))
    signed_props.set("Id", signed_props_id)

    signed_sig_props = etree.SubElement(signed_props, etree.QName(XADES_NS, "SignedSignatureProperties"))
    signing_time = etree.SubElement(signed_sig_props, etree.QName(XADES_NS, "SigningTime"))
    signing_time.text = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    signing_cert = etree.SubElement(signed_sig_props, etree.QName(XADES_NS, "SigningCertificate"))
    cert_elem_xades = etree.SubElement(signing_cert, etree.QName(XADES_NS, "Cert"))
    cert_digest_elem = etree.SubElement(cert_elem_xades, etree.QName(XADES_NS, "CertDigest"))
    dig_method = etree.SubElement(cert_digest_elem, etree.QName(DS_NS, "DigestMethod"))
    dig_method.set("Algorithm", "http://www.w3.org/2000/09/xmldsig#sha1")
    dig_val = etree.SubElement(cert_digest_elem, etree.QName(DS_NS, "DigestValue"))
    dig_val.text = cert_digest

    issuer_serial = etree.SubElement(cert_elem_xades, etree.QName(XADES_NS, "IssuerSerial"))
    issuer_name = etree.SubElement(issuer_serial, etree.QName(DS_NS, "X509IssuerName"))
    issuer_name.text = certificate.issuer.rfc4514_string()
    serial_number = etree.SubElement(issuer_serial, etree.QName(DS_NS, "X509SerialNumber"))
    serial_number.text = str(certificate.serial_number)

    # Guardar XML firmado
    os.makedirs(output_dir, exist_ok=True)
    filename = Path(xml_path).stem + "_firmado.xml"
    output_path = os.path.join(output_dir, filename)

    with open(output_path, "wb") as f:
        f.write(etree.tostring(tree, xml_declaration=True, encoding="UTF-8", pretty_print=True))

    return output_path


def validate_signed_xml(xml_path: str) -> dict:
    """Valida la estructura de un XML firmado."""
    try:
        with open(xml_path, "rb") as f:
            tree = etree.fromstring(f.read())

        sig_elements = tree.findall(f".//{{{DS_NS}}}Signature")
        return {
            "valido": len(sig_elements) > 0,
            "firmas_encontradas": len(sig_elements),
        }
    except Exception as e:
        return {"valido": False, "error": str(e)}
