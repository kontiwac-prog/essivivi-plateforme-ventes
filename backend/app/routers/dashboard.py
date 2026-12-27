"""Tableau de bord du responsable (GET /dashboard du diagramme de séquence)."""
from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_admin
from app.models import Boisson, Depot, LigneDepot, PointDepot, Utilisateur

router = APIRouter(prefix="/dashboard", tags=["Tableau de bord (admin)"],
                   dependencies=[Depends(require_admin)])


def _filtres(q, date_debut, date_fin, agent_id):
    if date_debut:
        q = q.where(Depot.date_heure >= date_debut)
    if date_fin:
        q = q.where(Depot.date_heure <= date_fin)
    if agent_id:
        q = q.where(Depot.agent_id == agent_id)
    return q


@router.get("")
def tableau_de_bord(
    date_debut: datetime | None = None,
    date_fin: datetime | None = None,
    agent_id: int | None = None,
    db: Session = Depends(get_db),
):
    args = (date_debut, date_fin, agent_id)

    total = db.execute(_filtres(
        select(func.coalesce(func.sum(Depot.montant_percu), 0), func.count(Depot.id)), *args
    )).one()

    perf_agents = db.execute(_filtres(
        select(Utilisateur.id, Utilisateur.matricule, Utilisateur.nom, Utilisateur.prenom,
               func.count(Depot.id), func.sum(Depot.montant_percu))
        .join(Depot, Depot.agent_id == Utilisateur.id)
        .group_by(Utilisateur.id, Utilisateur.matricule, Utilisateur.nom, Utilisateur.prenom)
        .order_by(func.sum(Depot.montant_percu).desc()), *args
    )).all()

    par_point = db.execute(_filtres(
        select(PointDepot.id, PointDepot.nom, PointDepot.type, PointDepot.latitude,
               PointDepot.longitude, func.count(Depot.id), func.sum(Depot.montant_percu))
        .join(Depot, Depot.point_depot_id == PointDepot.id)
        .group_by(PointDepot.id, PointDepot.nom, PointDepot.type, PointDepot.latitude, PointDepot.longitude)
        .order_by(func.sum(Depot.montant_percu).desc()), *args
    )).all()

    top_boissons = db.execute(_filtres(
        select(Boisson.id, Boisson.nom, func.sum(LigneDepot.quantite))
        .join(LigneDepot, LigneDepot.boisson_id == Boisson.id)
        .join(Depot, Depot.id == LigneDepot.depot_id)
        .group_by(Boisson.id, Boisson.nom)
        .order_by(func.sum(LigneDepot.quantite).desc()), *args
    )).all()

    points = [
        {"id": r[0], "nom": r[1], "type": r[2].value, "latitude": r[3], "longitude": r[4],
         "nb_depots": r[5], "montant_total": r[6]}
        for r in par_point
    ]
    return {
        "ventes_totales": total[0],
        "nombre_depots": total[1],
        "performance_agents": [
            {"agent_id": r[0], "matricule": r[1], "nom": f"{r[3]} {r[2]}",
             "nb_depots": r[4], "montant_total": r[5]}
            for r in perf_agents
        ],
        "point_le_plus_rentable": points[0] if points else None,
        "carte_points_depot": points,  # pour afficher la carte côté web
        "boissons_les_plus_vendues": [
            {"boisson_id": r[0], "nom": r[1], "quantite_totale": r[2]} for r in top_boissons
        ],
    }
