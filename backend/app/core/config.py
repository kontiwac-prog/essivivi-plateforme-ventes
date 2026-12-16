"""Configuration de l'application, lue depuis les variables d'environnement / .env"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "ESSIVIVI API"
    # SQLite en local pour démarrer ; PostgreSQL (Azure / RDS / local) en prod :
    # postgresql+psycopg2://user:motdepasse@hote:5432/essivivi
    database_url: str = "sqlite:///./essivivi.db"

    secret_key: str = "change-moi-en-production-cle-dev-32-caracteres-min"
    algorithm: str = "HS256"
    access_token_minutes: int = 60
    pre_auth_token_minutes: int = 5  # durée pour saisir le code 2FA
    otp_minutes: int = 5

    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    # En développement, le code 2FA est affiché dans la console du serveur
    # (à remplacer par un envoi SMS / e-mail réel en production).
    debug_2fa: bool = True


settings = Settings()
