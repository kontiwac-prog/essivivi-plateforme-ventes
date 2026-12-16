from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db import Base, engine
from app.routers import auth, catalogue, dashboard, depots, utilisateurs


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)  # crée les tables au démarrage (Alembic plus tard)
    yield


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in (auth.router, utilisateurs.router, catalogue.clients, catalogue.points,
          catalogue.boissons, depots.router, dashboard.router):
    app.include_router(r)


@app.get("/", tags=["Santé"])
def racine():
    return {"app": settings.app_name, "statut": "ok", "docs": "/docs"}
