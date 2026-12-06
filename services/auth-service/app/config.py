
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# Find the .env file in the service root directory
ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


class Settings(BaseSettings):

    SERVICE_NAME: str = "agileflow-service"
    SERVICE_PORT: int = 8000

    DATABASE_URL: str

    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_ISSUER: str = "agileflow-auth"

    AUTH_SERVICE_URL: str = "http://localhost:8001"
    PROJECT_SERVICE_URL: str = "http://localhost:8002"
    SPRINT_SERVICE_URL: str = "http://localhost:8003"

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
