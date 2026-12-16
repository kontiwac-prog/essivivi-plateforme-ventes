# ESSIVIVI — Backend FastAPI

API du projet « Développer des applications communicantes » (dépôts de boissons).

## Démarrage
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/Mac : source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env          # Linux/Mac : cp .env.example .env
python -m scripts.create_admin admin@essivivi.tg "MotDePasse123" "Nom" "Prénom"
uvicorn app.main:app --reload
```
Documentation interactive : http://127.0.0.1:8000/docs

## Flux d'authentification (2FA)
1. `POST /auth/login` {email, mot_de_passe} → `pre_auth_token` (le code 2FA s'affiche dans la console en dev)
2. `POST /auth/verify-2fa` {code} avec `Authorization: Bearer <pre_auth_token>` → `access_token` + rôle
3. Ensuite : `Authorization: Bearer <access_token>`

## Tests
```bash
python -m pytest -q
```
