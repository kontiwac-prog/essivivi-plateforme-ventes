"""Schémas Pydantic : ce que l'API reçoit et renvoie."""
from datetime import datetime, timezone
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models import Role, TypePoint


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---- Authentification ----
class LoginIn(BaseModel):
    email: EmailStr
    mot_de_passe: str


class LoginOut(BaseModel):
    pre_auth_token: str | None = None
    access_token: str | None = None
    message: str


class Verify2FAIn(BaseModel):
    code: str = Field(min_length=6, max_length=6)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: Role


# ---- Utilisateurs ----
class UtilisateurCreate(BaseModel):
    nom: str
    prenom: str
    email: EmailStr
    telephone: str
    mot_de_passe: str = Field(min_length=8)
    role: Role = Role.agent
    matricule: str | None = None


class UtilisateurUpdate(BaseModel):
    nom: str | None = None
    prenom: str | None = None
    telephone: str | None = None
    mot_de_passe: str | None = Field(default=None, min_length=8)
    matricule: str | None = None
    actif: bool | None = None


class UtilisateurOut(ORM):
    id: int
    nom: str
    prenom: str
    email: EmailStr
    telephone: str
    role: Role
    matricule: str | None
    actif: bool


# ---- Clients / points de dépôt / boissons ----
class ClientIn(BaseModel):
    nom: str
    prenom: str = ""
    telephone: str
    adresse: str = ""


class ClientOut(ClientIn, ORM):
    id: int
    agent_id: int | None


class PointDepotIn(BaseModel):
    nom: str
    type: TypePoint
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    adresse: str = ""
    client_id: int


class PointDepotOut(PointDepotIn, ORM):
    id: int


class BoissonIn(BaseModel):
    nom: str
    type_boisson: str = ""
    prix_unitaire: float = Field(gt=0)
    stock: int = Field(default=0, ge=0)


class BoissonOut(BoissonIn, ORM):
    id: int


# ---- Dépôts ----
class LigneDepotIn(BaseModel):
    boisson_id: int
    quantite: int = Field(gt=0)


class LigneDepotOut(ORM):
    boisson_id: int
    quantite: int
    prix_unitaire: float


class DepotIn(BaseModel):
    point_depot_id: int
    latitude: float = Field(ge=-90, le=90)  # GPS capté par l'application mobile
    longitude: float = Field(ge=-180, le=180)
    montant_percu: float = Field(ge=0)
    lignes: list[LigneDepotIn] = Field(min_length=1)


class DepotOut(ORM):
    id: int
    date_heure: datetime
    montant_percu: float
    latitude: float
    longitude: float
    agent_id: int
    point_depot_id: int
    lignes: list[LigneDepotOut]
    @field_validator("date_heure")
    @classmethod
    def en_utc(cls, valeur: datetime) -> datetime:
        return valeur if valeur.tzinfo else valeur.replace(tzinfo=timezone.utc)

class PasswordIn(BaseModel):
    ancien: str
    nouveau: str = Field(min_length=8)