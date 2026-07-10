"""Key-value settings model for emisor config and app preferences."""
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime

from ..database import Base


class Setting(Base):
    __tablename__ = "settings"

    key = Column(String(100), primary_key=True)
    value = Column(Text, nullable=False)
    encrypted = Column(Boolean, default=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Well-known setting keys:
    # emisor_rfc, emisor_nombre, emisor_cp, emisor_regimen
    # csd_cert_path, csd_key_encrypted, csd_key_salt
    # pac_type, pac_username_enc, pac_password_enc
    # last_serie, last_folio
