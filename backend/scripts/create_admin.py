"""Crée le premier compte administrateur.
Usage : python -m scripts.create_admin admin@essivivi.tg "MotDePasse123" "Nom" "Prénom"
"""
import sys

from sqlalchemy import select

from app.core.security import hash_password
from app.db import Base, SessionLocal, engine
from app.models import Role, Utilisateur


def main(email: str, mot_de_passe: str, nom: str = "Admin", prenom: str = "ESSIVIVI"):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.scalar(select(Utilisateur).where(Utilisateur.email == email)):
            print("Cet e-mail existe déjà.")
            return
        db.add(Utilisateur(nom=nom, prenom=prenom, email=email, telephone="",
                           mot_de_passe_hash=hash_password(mot_de_passe), role=Role.admin))
        db.commit()
        print(f"Administrateur {email} créé.")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(*sys.argv[1:5])
