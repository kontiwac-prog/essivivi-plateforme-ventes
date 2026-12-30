"""Dépôts de boissons (POST /depots du diagramme de séquence)."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app import schemas
from app.db import get_db
from app.deps import get_current_user, require_agent
from app.models import Boisson, Depot, LigneDepot, PointDepot, Role, Utilisateur

router = APIRouter(prefix="/depots", tags=["Dépôts"])


@router.post("", response_model=schemas.DepotOut, status_code=201)
def enregistrer_depot(
    data: schemas.DepotIn,
    user: Utilisateur = Depends(require_agent),
    db: Session = Depends(get_db),
):
    """L'agent connecté enregistre un dépôt ; l'heure est fixée par le serveur."""
    if not db.get(PointDepot, data.point_depot_id):
        raise HTTPException(404, "Point de dépôt introuvable")

    depot = Depot(
        date_heure=datetime.now(timezone.utc),
        montant_percu=data.montant_percu,
        latitude=data.latitude,
        longitude=data.longitude,
        agent_id=user.id,
        point_depot_id=data.point_depot_id,
    )
    for l in data.lignes:
        boisson = db.get(Boisson, l.boisson_id)
        if not boisson:
            raise HTTPException(404, f"Boisson {l.boisson_id} introuvable")
        if boisson.stock < l.quantite:
            raise HTTPException(400, f"Stock insuffisant pour {boisson.nom} ({boisson.stock})")
        boisson.stock -= l.quantite
        depot.lignes.append(
            LigneDepot(boisson_id=boisson.id, quantite=l.quantite, prix_unitaire=boisson.prix_unitaire)
        )
    db.add(depot)
    db.commit()
    return depot


@router.get("", response_model=list[schemas.DepotOut])
def lister_depots(
    agent_id: int | None = None,
    date_debut: datetime | None = None,
    date_fin: datetime | None = None,
    user: Utilisateur = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Un agent ne voit que son historique ; l'administrateur voit tout (filtrable)."""
    q = select(Depot).options(selectinload(Depot.lignes)).order_by(Depot.date_heure.desc())
    if user.role == Role.agent:
        q = q.where(Depot.agent_id == user.id)
    elif agent_id:
        q = q.where(Depot.agent_id == agent_id)
    if date_debut:
        q = q.where(Depot.date_heure >= date_debut)
    if date_fin:
        q = q.where(Depot.date_heure <= date_fin)
    return db.scalars(q).all()
