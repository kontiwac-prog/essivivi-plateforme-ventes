"""Connexion à la base de données (SQLAlchemy).

Supporte SQLite (dev local), PostgreSQL et MySQL / TiDB Cloud (connexion TLS obligatoire).
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

url = settings.database_url
connect_args: dict = {}
engine_kwargs: dict = {}

if url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
elif url.startswith("mysql"):
    # TiDB Cloud exige TLS : on vérifie le certificat avec les autorités de certif. de `certifi`
    import certifi

    connect_args = {"ssl": {"ca": certifi.where()}}
    engine_kwargs = {"pool_pre_ping": True, "pool_recycle": 300, "pool_size": 5, "max_overflow": 5}

engine = create_engine(url, connect_args=connect_args, **engine_kwargs)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
