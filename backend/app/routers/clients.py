"""Clients catalog router."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.client import Client

router = APIRouter()


@router.get("/clients")
def list_clients(db: Session = Depends(get_db)):
    """Return all saved clients."""
    clients = db.query(Client).order_by(Client.nombre).all()
    return [c.to_dict() for c in clients]


@router.post("/clients")
def create_client(data: dict, db: Session = Depends(get_db)):
    """Create a new client (receptor)."""
    existing = db.query(Client).filter(Client.rfc == data["rfc"]).first()
    if existing:
        raise HTTPException(status_code=400, detail="Ya existe un cliente con ese RFC")
    client = Client(
        rfc=data["rfc"],
        nombre=data["nombre"],
        regimen_fiscal=data.get("regimen_fiscal", ""),
        codigo_postal=data.get("codigo_postal", ""),
        uso_cfdi_default=data.get("uso_cfdi_default", "G01"),
        email=data.get("email", ""),
    )
    db.add(client)
    db.commit()
    db.refresh(client)
    return client.to_dict()


@router.get("/clients/search")
def search_client(q: str = "", db: Session = Depends(get_db)):
    """Search client by RFC or name."""
    clients = db.query(Client).filter(
        (Client.rfc.contains(q.upper())) | (Client.nombre.contains(q))
    ).limit(20).all()
    return [c.to_dict() for c in clients]


@router.delete("/clients/{client_id}")
def delete_client(client_id: int, db: Session = Depends(get_db)):
    """Delete a client."""
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    db.delete(client)
    db.commit()
    return {"status": "ok"}
