"""Modèles de données — d'après le diagramme de classes.

Utilisateur (Administrateur / AgentCommercial) -> une seule table avec un champ `role`.
Depot 1--* LigneDepot *--1 Boisson ; Depot *--1 PointDepot ; Client 1--* PointDepot.
"""
import enum
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Role(str, enum.Enum):
    admin = "admin"
    agent = "agent"


class TypePoint(str, enum.Enum):
    BAR = "BAR"
    RESTAURANT = "RESTAURANT"
    CAFETTE = "CAFETTE"


class Utilisateur(Base):
    __tablename__ = "utilisateurs"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    telephone: Mapped[str] = mapped_column(String(30))
    mot_de_passe_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[Role] = mapped_column(Enum(Role), default=Role.agent)
    matricule: Mapped[str | None] = mapped_column(String(30), unique=True, nullable=True)
    actif: Mapped[bool] = mapped_column(Boolean, default=True)
    double_facteur_actif: Mapped[bool] = mapped_column(Boolean, default=True)

    depots: Mapped[list["Depot"]] = relationship(back_populates="agent")


class Code2FA(Base):
    __tablename__ = "codes_2fa"

    id: Mapped[int] = mapped_column(primary_key=True)
    utilisateur_id: Mapped[int] = mapped_column(ForeignKey("utilisateurs.id"))
    code_hash: Mapped[str] = mapped_column(String(64))
    expire_le: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    utilise: Mapped[bool] = mapped_column(Boolean, default=False)
    essais: Mapped[int] = mapped_column(Integer, default=0)


class Client(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    prenom: Mapped[str] = mapped_column(String(100), default="")
    telephone: Mapped[str] = mapped_column(String(30))
    adresse: Mapped[str] = mapped_column(String(255), default="")
    agent_id: Mapped[int | None] = mapped_column(ForeignKey("utilisateurs.id"), nullable=True)

    points_depot: Mapped[list["PointDepot"]] = relationship(back_populates="client")


class PointDepot(Base):
    __tablename__ = "points_depot"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(150))
    type: Mapped[TypePoint] = mapped_column(Enum(TypePoint))
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    adresse: Mapped[str] = mapped_column(String(255), default="")
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"))

    client: Mapped[Client] = relationship(back_populates="points_depot")


class Boisson(Base):
    __tablename__ = "boissons"

    id: Mapped[int] = mapped_column(primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    type_boisson: Mapped[str] = mapped_column(String(50), default="")
    prix_unitaire: Mapped[float] = mapped_column(Float)
    stock: Mapped[int] = mapped_column(Integer, default=0)


class Depot(Base):
    __tablename__ = "depots"

    id: Mapped[int] = mapped_column(primary_key=True)
    date_heure: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    montant_percu: Mapped[float] = mapped_column(Float)
    latitude: Mapped[float] = mapped_column(Float)  # position GPS de l'agent
    longitude: Mapped[float] = mapped_column(Float)
    agent_id: Mapped[int] = mapped_column(ForeignKey("utilisateurs.id"), index=True)
    point_depot_id: Mapped[int] = mapped_column(ForeignKey("points_depot.id"), index=True)

    agent: Mapped[Utilisateur] = relationship(back_populates="depots")
    point_depot: Mapped[PointDepot] = relationship()
    lignes: Mapped[list["LigneDepot"]] = relationship(
        back_populates="depot", cascade="all, delete-orphan"
    )


class LigneDepot(Base):
    __tablename__ = "lignes_depot"

    id: Mapped[int] = mapped_column(primary_key=True)
    depot_id: Mapped[int] = mapped_column(ForeignKey("depots.id"))
    boisson_id: Mapped[int] = mapped_column(ForeignKey("boissons.id"))
    quantite: Mapped[int] = mapped_column(Integer)
    prix_unitaire: Mapped[float] = mapped_column(Float)

    depot: Mapped[Depot] = relationship(back_populates="lignes")
    boisson: Mapped[Boisson] = relationship()
