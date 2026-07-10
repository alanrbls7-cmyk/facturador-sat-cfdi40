"""CSF (Constancia de Situación Fiscal) PDF text extraction and parsing."""
import re
from typing import Optional

import pdfplumber

from ..schemas.csf import CsfData


def _extract_text_from_pdf(pdf_path: str) -> str:
    """Extract all text from a PDF using pdfplumber."""
    full_text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    full_text += text + "\n"
    except Exception as e:
        raise ValueError(f"No se pudo leer el PDF: {e}")
    return full_text


def _find_rfc(text: str) -> tuple[Optional[str], float]:
    """Extract RFC using multiple fallback patterns."""
    patterns = [
        r'RFC[:\s]*([A-ZÑ&]{3,4}\d{6}[A-Z0-9]{2,3})',
        r'Registro\s*Federal\s*de\s*Contribuyentes[:\s]*([A-ZÑ&]{3,4}\d{6}[A-Z0-9]{2,3})',
        r'\b([A-ZÑ&]{3,4}\d{6}[A-Z0-9]{2,3})\b',
    ]
    for i, pattern in enumerate(patterns):
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            confidence = 0.95 if i == 0 else (0.8 if i == 1 else 0.6)
            return match.group(1).strip().upper(), confidence
    return None, 0.0


def _find_nombre(text: str) -> tuple[Optional[str], float]:
    """Extract business name / taxpayer name."""
    patterns = [
        r'(?:Nombre\s*o\s*Raz[oó]n\s*Social|Nombre\s*del\s*Contribuyente|Raz[oó]n\s*Social|Denominaci[oó]n\s*o\s*Raz[oó]n\s*Social)[:\s]*\n?\s*([^\n]+)',
        r'(?:Nombre|Raz[oó]n\s*Social)[:\s]*([^\n]+)',
    ]
    for i, pattern in enumerate(patterns):
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            nombre = match.group(1).strip()
            if len(nombre) > 3:
                confidence = 0.9 if i == 0 else 0.7
                return nombre, confidence
    return None, 0.0


def _find_cp(text: str) -> tuple[Optional[str], float]:
    """Extract postal code."""
    patterns = [
        r'C[oó]digo\s*Postal[:\s]*(\d{5})',
        r'C\.?\s*P\.?[:\s]*(\d{5})',
        r'\bDomicilio\s*Fiscal\b.*?(\d{5})',
    ]
    for i, pattern in enumerate(patterns):
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE | re.DOTALL)
        if match:
            confidence = 0.95 if i == 0 else (0.8 if i == 1 else 0.5)
            return match.group(1).strip(), confidence
    return None, 0.0


def _find_regimen(text: str) -> tuple[Optional[str], Optional[str], float]:
    """Extract tax regime: code and description.
    Returns (codigo, descripcion, confidence).
    """
    patterns = [
        r'R[eé]gimen\s*Fiscal[:\s]*(\d{3})\s*[-–—]\s*([^\n]+)',
        r'R[eé]gimen\s*Fiscal[:\s]*(\d{3})\s*([^\n]+)',
        r'R[eé]gimen[:\s]*(\d{3})\s*[-–—]\s*([^\n]+)',
    ]
    for i, pattern in enumerate(patterns):
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            codigo = match.group(1).strip()
            descripcion = match.group(2).strip()
            confidence = 0.9 if i == 0 else (0.75 if i == 1 else 0.6)
            return codigo, f"{codigo} - {descripcion}", confidence
    return None, None, 0.0


def extract_csf_data(pdf_path: str) -> CsfData:
    """Extract all fiscal data from a SAT CSF PDF.

    Returns a CsfData object with extracted fields and confidence scores.
    """
    text = _extract_text_from_pdf(pdf_path)

    if not text.strip():
        return CsfData(
            raw_text="",
            confidence=0.0,
            warnings=["No se pudo extraer texto del PDF. ¿El archivo es un PDF válido del SAT?"],
        )

    rfc, rfc_conf = _find_rfc(text)
    nombre, nombre_conf = _find_nombre(text)
    cp, cp_conf = _find_cp(text)
    regimen_codigo, regimen, regimen_conf = _find_regimen(text)

    warnings = []
    if not rfc:
        warnings.append("No se encontró el RFC en el PDF. Verifica los datos manualmente.")
    if not nombre:
        warnings.append("No se encontró la Razón Social en el PDF.")
    if not cp:
        warnings.append("No se encontró el Código Postal en el PDF.")
    if not regimen:
        warnings.append("No se encontró el Régimen Fiscal en el PDF.")

    scores = [rfc_conf, nombre_conf, cp_conf, regimen_conf]
    overall_confidence = sum(scores) / len(scores) if scores else 0.0

    return CsfData(
        rfc=rfc or "",
        nombre=nombre or "",
        codigo_postal=cp or "",
        regimen_fiscal=regimen or "",
        regimen_codigo=regimen_codigo or "",
        raw_text=text[:2000],
        confidence=round(overall_confidence, 2),
        warnings=warnings,
    )
