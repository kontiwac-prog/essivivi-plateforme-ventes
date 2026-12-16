"""Authentification en 2 étapes (diagramme de séquence) :
1. POST /auth/login       -> vérifie email + mot de passe, envoie le code 2FA
2. POST /auth/verify-2fa  -> vérifie le code, renvoie le jeton d'accès + rôle
"""
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import schemas
from app.core.config import settings
from app.core.security import (
    check_otp, create_token, generate_otp, hash_otp, verify_password,
)
from app.db import get_db
from app.deps import get_current_user, get_pre_auth_user
from app.models import Code2FA, Utilisateur

router = APIRouter(prefix="/auth", tags=["Authentification"])


def envoyer_code_2fa(user: Utilisateur, code: str) -> None:
    """Point d'extension : brancher ici un service SMS (ex. Twilio) ou e-mail (SMTP)."""
    if settings.debug_2fa:
        print(f"[2FA] Code pour {user.email} : {code}")


@router.post("/login", response_model=schemas.LoginOut)
def login(data: schemas.LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(Utilisateur).where(Utilisateur.email == data.email))
    if not user or not verify_password(data.mot_de_passe, user.mot_de_passe_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Identifiants invalides")
    if not user.actif:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Compte désactivé")

    if not user.double_facteur_actif:
        token = create_token(user.id, "access", settings.access_token_minutes)
        return schemas.LoginOut(access_token=token, message="Connecté")

    code = generate_otp()
    db.add(Code2FA(
        utilisateur_id=user.id,
        code_hash=hash_otp(code),
        expire_le=datetime.now(timezone.utc) + timedelta(minutes=settings.otp_minutes),
    ))
    db.commit()
    envoyer_code_2fa(user, code)
    return schemas.LoginOut(
        pre_auth_token=create_token(user.id, "pre_2fa", settings.pre_auth_token_minutes),
        message="Code 2FA envoyé",
    )


@router.post("/verify-2fa", response_model=schemas.TokenOut)
def verify_2fa(
    data: schemas.Verify2FAIn,
    user: Utilisateur = Depends(get_pre_auth_user),
    db: Session = Depends(get_db),
):
    maintenant = datetime.now(timezone.utc)
    candidats = db.scalars(
        select(Code2FA).where(Code2FA.utilisateur_id == user.id, Code2FA.utilise.is_(False))
    ).all()
    for c in candidats:
        expire = c.expire_le if c.expire_le.tzinfo else c.expire_le.replace(tzinfo=timezone.utc)
        if expire > maintenant and check_otp(data.code, c.code_hash):
            c.utilise = True
            db.commit()
            token = create_token(user.id, "access", settings.access_token_minutes)
            return schemas.TokenOut(access_token=token, role=user.role)
    raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Code invalide ou expiré")


@router.get("/me", response_model=schemas.UtilisateurOut)
def me(user: Utilisateur = Depends(get_current_user)):
    return user
