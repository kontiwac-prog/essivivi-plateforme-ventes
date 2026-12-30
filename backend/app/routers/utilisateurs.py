"""Gestion des comptes (cas d'utilisation de l'Administrateur)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import schemas
from app.core.security import hash_password
from app.db import get_db
from app.deps import require_admin
from app.models import Utilisateur

router = APIRouter(prefix="/utilisateurs", tags=["Utilisateurs (admin)"],
                   dependencies=[Depends(require_admin)])


def verifier_matricule(db: Session, matricule: str | None, user_id: int | None = None):
    if matricule is None:
        return
    existant = db.scalar(select(Utilisateur).where(Utilisateur.matricule == matricule))
    if existant and existant.id != user_id:
        raise HTTPException(status.HTTP_409_CONFLICT, "Matricule déjà utilisé")


@router.post("", response_model=schemas.UtilisateurOut, status_code=201)
def creer(data: schemas.UtilisateurCreate, db: Session = Depends(get_db)):
    if db.scalar(select(Utilisateur).where(Utilisateur.email == data.email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "E-mail déjà utilisé")
    verifier_matricule(db, data.matricule)
    user = Utilisateur(
        **data.model_dump(exclude={"mot_de_passe"}),
        mot_de_passe_hash=hash_password(data.mot_de_passe),
    )
    db.add(user)
    db.commit()
    return user


@router.get("", response_model=list[schemas.UtilisateurOut])
def lister(db: Session = Depends(get_db)):
    return db.scalars(select(Utilisateur).order_by(Utilisateur.id)).all()


@router.patch("/{user_id}", response_model=schemas.UtilisateurOut)
def modifier(user_id: int, data: schemas.UtilisateurUpdate, db: Session = Depends(get_db)):
    user = db.get(Utilisateur, user_id)
    if not user:
        raise HTTPException(404, "Utilisateur introuvable")
    champs = data.model_dump(exclude_unset=True, exclude_none=True)
    verifier_matricule(db, champs.get("matricule"), user_id)
    if "mot_de_passe" in champs:
        user.mot_de_passe_hash = hash_password(champs.pop("mot_de_passe"))
    for k, v in champs.items():
        setattr(user, k, v)
    db.commit()
    return user