"""CSF upload and parsing router."""
import shutil
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas.csf import CsfData, CsfSaveRequest
from ..services.csf_parser import extract_csf_data
from ..models.settings_model import Setting

router = APIRouter()


@router.post("/csf/upload", response_model=CsfData)
async def upload_csf(file: UploadFile = File(...)):
    """Upload a CSF PDF, extract fiscal data, return structured result."""
    # Save temp file
    temp_dir = Path("data/temp")
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_path = temp_dir / f"csf_{file.filename}"
    with open(temp_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        result = extract_csf_data(str(temp_path))
        return result
    finally:
        # Clean up temp file
        if temp_path.exists():
            temp_path.unlink()


@router.post("/csf/save")
def save_csf(data: CsfSaveRequest, db: Session = Depends(get_db)):
    """Save verified CSF data as emisor configuration."""
    settings_map = {
        "emisor_rfc": data.rfc,
        "emisor_nombre": data.nombre,
        "emisor_cp": data.codigo_postal,
        "emisor_regimen": data.regimen_fiscal,
        "emisor_regimen_codigo": data.regimen_codigo,
    }
    for key, value in settings_map.items():
        setting = db.query(Setting).filter(Setting.key == key).first()
        if setting:
            setting.value = value
        else:
            db.add(Setting(key=key, value=value))
    db.commit()
    return {"status": "ok", "message": "Datos del emisor guardados correctamente"}
