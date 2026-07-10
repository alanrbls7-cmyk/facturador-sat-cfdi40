"""Input validators for RFC, CP, amounts."""
import re
from decimal import Decimal, ROUND_HALF_UP


def validar_rfc(rfc: str) -> bool:
    """Validate Mexican RFC format (persona moral or fisica)."""
    rfc = rfc.strip().upper()
    # Persona Moral: 3 letters + 6 digits (date) + 3 chars
    # Persona Fisica: 4 letters + 6 digits (date) + 3 chars
    pattern = r'^[A-ZÑ&]{3,4}\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])[A-Z0-9]{2}[0-9A]$'
    # Also accept generic RFCs
    if rfc in ("XAXX010101000", "XEXX010101000"):
        return True
    return bool(re.match(pattern, rfc))


def validar_codigo_postal(cp: str) -> bool:
    """Validate 5-digit Mexican postal code."""
    return bool(re.match(r'^\d{5}$', cp.strip()))


def redondear(valor: float, decimales: int = 2) -> str:
    """Round a float to N decimals and return as string for XML."""
    d = Decimal(str(valor)).quantize(
        Decimal("0." + "0" * decimales), rounding=ROUND_HALF_UP
    )
    return str(d)


def redondear_6(valor: float) -> str:
    """Round to 6 decimals (used for Cantidad in CFDI)."""
    return redondear(valor, 6)


def format_iva_tasa(tasa: float) -> str:
    """Format IVA rate to 6 decimals string for XML."""
    return f"{tasa:.6f}"
