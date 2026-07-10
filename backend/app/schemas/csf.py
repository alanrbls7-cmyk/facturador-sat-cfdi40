"""Pydantic schemas for CSF data extraction."""
from pydantic import BaseModel, Field


class CsfData(BaseModel):
    rfc: str = ""
    nombre: str = ""
    codigo_postal: str = ""
    regimen_fiscal: str = ""
    regimen_codigo: str = ""
    raw_text: str = ""
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    warnings: list[str] = Field(default_factory=list)


class CsfSaveRequest(BaseModel):
    rfc: str
    nombre: str
    codigo_postal: str
    regimen_fiscal: str
    regimen_codigo: str
