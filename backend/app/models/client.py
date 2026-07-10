"""Client (receptor) ORM model."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime

from ..database import Base


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    rfc = Column(String(13), nullable=False, unique=True)
    nombre = Column(String(255), nullable=False)
    regimen_fiscal = Column(String(10))
    codigo_postal = Column(String(5))
    uso_cfdi_default = Column(String(3), default="G01")
    email = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "rfc": self.rfc,
            "nombre": self.nombre,
            "regimen_fiscal": self.regimen_fiscal,
            "codigo_postal": self.codigo_postal,
            "uso_cfdi_default": self.uso_cfdi_default,
            "email": self.email,
        }
