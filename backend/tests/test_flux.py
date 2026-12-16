"""Test du flux complet : admin -> agent -> 2FA -> dépôt -> tableau de bord."""
import os
os.environ["DATABASE_URL"] = "sqlite:///./test.db"

import pytest
from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app
import app.routers.auth as auth_router
from scripts.create_admin import main as create_admin

codes = {}
auth_router.envoyer_code_2fa = lambda user, code: codes.__setitem__(user.email, code)


@pytest.fixture(scope="module")
def client():
    Base.metadata.drop_all(engine)
    create_admin("admin@test.tg", "MotDePasse123")
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(engine)


def se_connecter(c, email, mdp):
    r = c.post("/auth/login", json={"email": email, "mot_de_passe": mdp})
    assert r.status_code == 200, r.text
    pre = r.json()["pre_auth_token"]
    r = c.post("/auth/verify-2fa", json={"code": codes[email]},
               headers={"Authorization": f"Bearer {pre}"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}, r.json()["role"]


def test_flux(client):
    # mauvais mot de passe / jeton 2FA inutilisable comme accès
    assert client.post("/auth/login", json={"email": "admin@test.tg", "mot_de_passe": "x"}).status_code == 401
    r = client.post("/auth/login", json={"email": "admin@test.tg", "mot_de_passe": "MotDePasse123"})
    pre = r.json()["pre_auth_token"]
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {pre}"}).status_code == 401
    assert client.post("/auth/verify-2fa", json={"code": "000000"},
                       headers={"Authorization": f"Bearer {pre}"}).status_code == 401

    admin, role = se_connecter(client, "admin@test.tg", "MotDePasse123")
    assert role == "admin"

    # l'admin crée un agent et le catalogue
    r = client.post("/utilisateurs", headers=admin, json={
        "nom": "Kossi", "prenom": "Ama", "email": "agent@test.tg", "telephone": "90000000",
        "mot_de_passe": "AgentPass123", "role": "agent", "matricule": "AG001"})
    assert r.status_code == 201, r.text
    bid = client.post("/boissons", headers=admin, json={
        "nom": "Beaufort", "type_boisson": "Bière", "prix_unitaire": 700, "stock": 100}).json()["id"]
    cid = client.post("/clients", headers=admin, json={"nom": "Bar Chez Tonton", "telephone": "91000000"}).json()["id"]
    pid = client.post("/points-depot", headers=admin, json={
        "nom": "Bar Tonton", "type": "BAR", "latitude": 6.13, "longitude": 1.22, "client_id": cid}).json()["id"]

    # l'agent se connecte, enregistre un dépôt
    agent, role = se_connecter(client, "agent@test.tg", "AgentPass123")
    assert role == "agent"
    assert client.get("/dashboard", headers=agent).status_code == 403
    assert client.post("/utilisateurs", headers=agent, json={}).status_code in (403, 422)
    r = client.post("/depots", headers=agent, json={
        "point_depot_id": pid, "latitude": 6.131, "longitude": 1.221, "montant_percu": 14000,
        "lignes": [{"boisson_id": bid, "quantite": 20}]})
    assert r.status_code == 201, r.text
    assert client.post("/depots", headers=agent, json={
        "point_depot_id": pid, "latitude": 6.1, "longitude": 1.2, "montant_percu": 1,
        "lignes": [{"boisson_id": bid, "quantite": 999}]}).status_code == 400
    assert len(client.get("/depots", headers=agent).json()) == 1

    # tableau de bord
    d = client.get("/dashboard", headers=admin).json()
    assert d["ventes_totales"] == 14000 and d["nombre_depots"] == 1
    assert d["point_le_plus_rentable"]["nom"] == "Bar Tonton"
    assert d["performance_agents"][0]["matricule"] == "AG001"
    assert d["boissons_les_plus_vendues"][0]["quantite_totale"] == 20

    # compte désactivé -> connexion refusée
    uid = [u for u in client.get("/utilisateurs", headers=admin).json() if u["email"] == "agent@test.tg"][0]["id"]
    client.patch(f"/utilisateurs/{uid}", headers=admin, json={"actif": False})
    assert client.post("/auth/login", json={"email": "agent@test.tg", "mot_de_passe": "AgentPass123"}).status_code == 403
