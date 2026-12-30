"""Dépendances FastAPI : utilisateur courant et contrôle des rôles."""
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.db import get_db
from app.models import Role, Utilisateur

bearer = HTTPBearer()


def _user_from_token(creds: HTTPAuthorizationCredentials, db: Session, scope: str) -> Utilisateur:
    erreur = HTTPException(status.HTTP_401_UNAUTHORIZED, "Jeton invalide ou expiré")
    try:
        payload = decode_token(creds.credentials)
    except jwt.PyJWTError:
        raise erreur
    if payload.get("scope") != scope:
        raise erreur
    user = db.get(Utilisateur, int(payload["sub"]))
    if user is None or not user.actif:
        raise erreur
    return user


def get_pre_auth_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)
) -> Utilisateur:
    return _user_from_token(creds, db, "pre_2fa")


def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)
) -> Utilisateur:
    return _user_from_token(creds, db, "access")


def require_admin(user: Utilisateur = Depends(get_current_user)) -> Utilisateur:
    if user.role != Role.admin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Réservé à l'administrateur")
    return user

def require_agent(user: Utilisateur = Depends(get_current_user)) -> Utilisateur:
    if user.role != Role.agent:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Réservé aux agents commerciaux")
    return user