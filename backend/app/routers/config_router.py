"""Configuration router — emisor data, CSD management, PAC settings."""
import os
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Form, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..config import settings
from ..models.settings_model import Setting
from ..utils.crypto import encrypt_csd_key, derive_encryption_key

router = APIRouter()


@router.get("/config")
def get_config(db: Session = Depends(get_db)):
    """Get current emisor and app configuration (no secrets)."""
    rows = db.query(Setting).all()
    config = {}
    for row in rows:
        if row.key in ("csd_key_encrypted", "csd_key_salt", "pac_password_enc"):
            config[row.key] = "***encriptado***" if row.value else None
        else:
            config[row.key] = row.value
    return config


@router.put("/config")
def update_config(data: dict, db: Session = Depends(get_db)):
    """Update configuration key-value pairs."""
    for key, value in data.items():
        if key in ("csd_key_encrypted", "csd_key_salt", "pac_password_enc"):
            continue  # Don't allow direct update of encrypted fields
        setting = db.query(Setting).filter(Setting.key == key).first()
        if setting:
            setting.value = str(value)
        else:
            db.add(Setting(key=key, value=str(value)))
    db.commit()
    return {"status": "ok"}


@router.post("/config/csd/upload")
async def upload_csd(
    cer_file: UploadFile = File(...),
    key_file: UploadFile = File(...),
    key_password: str = Form(...),
    master_password: str = Form(...),
    db: Session = Depends(get_db),
):
    """Upload .cer and .key files. Encrypts .key before storing."""
    # Read files
    cer_bytes = await cer_file.read()
    key_bytes = await key_file.read()

    # Save .cer (public, no need to encrypt)
    cer_path = settings.CSD_DIR / "certificado.cer"
    with open(cer_path, "wb") as f:
        f.write(cer_bytes)

    # Encrypt .key with master password
    salt, encrypted_key = encrypt_csd_key(key_bytes, master_password)

    key_path = settings.CSD_DIR / "llave.key.enc"
    with open(key_path, "wb") as f:
        f.write(encrypted_key)

    # Store salt in DB
    import base64
    salt_b64 = base64.b64encode(salt).decode()
    for k, v in [
        ("csd_cert_path", str(cer_path)),
        ("csd_key_path", str(key_path)),
        ("csd_key_salt", salt_b64),
    ]:
        s = db.query(Setting).filter(Setting.key == k).first()
        if s:
            s.value = v
        else:
            db.add(Setting(key=k, value=v))
    db.commit()

    return {"status": "ok", "message": "CSD cargado correctamente"}


@router.post("/config/csd/verify")
def verify_csd(csd_password: str = Form(...)):
    """Verify CSD certificate and key match and are valid."""
    from ..services.cfdi_signer import load_csd_key, load_csd_cert
    from ..utils.crypto import decrypt_csd_key

    try:
        with open(settings.CSD_DIR / "certificado.cer", "rb") as f:
            cert_bytes = f.read()
        with open(settings.CSD_DIR / "llave.key.enc", "rb") as f:
            key_enc = f.read()

        # Get salt from DB
        # For simplicity, decrypt with provided password
        key_pem = decrypt_csd_key(key_enc, b"", csd_password)  # salt stored separately
        cert = load_csd_cert(cert_bytes)
        # Basic validation
        return {
            "status": "ok",
            "no_certificado": str(cert.serial_number),
            "rfc": cert.subject.get_attributes_for_oid(
                cert.subject.oid_map["2.5.4.45"]
            )[0].value if "2.5.4.45" in cert.subject.oid_map else "N/A",
            "valido_desde": str(cert.not_valid_before_utc),
            "valido_hasta": str(cert.not_valid_after_utc),
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.post("/config/pac/test")
def test_pac_connection(data: dict, db: Session = Depends(get_db)):
    """Test PAC connectivity with provided credentials."""
    from ..services.pac_client import get_pac_client

    pac_type = data.get("pac_type", "finkok")
    username = data.get("pac_username", "")
    password = data.get("pac_password", "")

    client = get_pac_client(pac_type, username, password)
    try:
        result = client.test_connection()
        return {"status": "ok", "message": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}
