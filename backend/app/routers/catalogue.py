"""Clients, points de dépôt et boissons.
Lecture + création : tout utilisateur connecté (l'agent enregistre clients / dépôts sur le terrain).
Modification et suppression : administrateur.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import schemas
from app.db import get_db
from app.deps import get_current_user, require_admin
from app.models import Boisson, Client, PointDepot, Role, Utilisateur

clients = APIRouter(prefix="/clients", tags=["Clients"], dependencies=[Depends(get_current_user)])
points = APIRouter(prefix="/points-depot", tags=["Points de dépôt"],
                   dependencies=[Depends(get_current_user)])
boissons = APIRouter(prefix="/boissons", tags=["Boissons"], dependencies=[Depends(get_current_user)])


def _get_or_404(db: Session, model, obj_id: int):
    obj = db.get(model, obj_id)
    if not obj:
        raise HTTPException(404, f"{model.__name__} introuvable")
    return obj


# ---- Clients ----
@clients.post("", response_model=schemas.ClientOut, status_code=201)
def creer_client(
    data: schemas.ClientIn,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    obj = Client(**data.model_dump())
    if user.role == Role.agent:
        obj.agent_id = user.id
    db.add(obj)
    db.commit()
    return obj


@clients.get("", response_model=list[schemas.ClientOut])
def lister_clients(
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = select(Client).order_by(Client.nom)
    if user.role == Role.agent:
        q = q.where(Client.agent_id == user.id)
    return db.scalars(q).all()


@clients.put("/{id}", response_model=schemas.ClientOut, dependencies=[Depends(require_admin)])
def modifier_client(id: int, data: schemas.ClientIn, db: Session = Depends(get_db)):
    obj = _get_or_404(db, Client, id)
    for k, v in data.model_dump().items():
        setattr(obj, k, v)
    db.commit()
    return obj


# ---- Points de dépôt ----
@points.post("", response_model=schemas.PointDepotOut, status_code=201)
def creer_point(
    data: schemas.PointDepotIn,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    client = _get_or_404(db, Client, data.client_id)
    if user.role == Role.agent and client.agent_id != user.id:
        raise HTTPException(403, "Ce client n'est pas le vôtre")
    obj = PointDepot(**data.model_dump())
    db.add(obj)
    db.commit()
    return obj


@points.get("", response_model=list[schemas.PointDepotOut])
def lister_points(
    client_id: int | None = None,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = select(PointDepot)
    if user.role == Role.agent:
        q = q.join(Client).where(Client.agent_id == user.id)
    if client_id:
        q = q.where(PointDepot.client_id == client_id)
    return db.scalars(q).all()


# ---- Boissons ----
@boissons.post("", response_model=schemas.BoissonOut, status_code=201,
               dependencies=[Depends(require_admin)])
def creer_boisson(data: schemas.BoissonIn, db: Session = Depends(get_db)):
    obj = Boisson(**data.model_dump())
    db.add(obj)
    db.commit()
    return obj


@boissons.get("", response_model=list[schemas.BoissonOut])
def lister_boissons(db: Session = Depends(get_db)):
    return db.scalars(select(Boisson).order_by(Boisson.nom)).all()
