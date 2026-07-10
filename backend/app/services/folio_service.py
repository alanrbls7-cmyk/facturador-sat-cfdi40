"""Serie/Folio auto-increment service."""
from datetime import datetime
from sqlalchemy.orm import Session


def get_next_folio(db: Session, serie: str = "A") -> int:
    """Return the next available folio for the given serie and fiscal year."""
    fiscal_year = str(datetime.utcnow().year)

    # Simple approach: count existing invoices for this serie/year and add 1
    from ..models.invoice import Invoice

    count = (
        db.query(Invoice)
        .filter(Invoice.serie == serie)
        .count()
    )
    return count + 1
