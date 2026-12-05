"""Application settings loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent


class Settings(BaseSettings):
    """Runtime configuration for the Allergy Pattern Discovery API."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "Allergy Pattern Discovery API"
    app_version: str = "0.1.0"
    environment: str = "development"

    # Comma-separated list of allowed frontend origins.
    cors_origins: str = "http://localhost:3000"

    data_raw_dir: Path = PROJECT_ROOT / "data" / "raw"
    data_processed_dir: Path = PROJECT_ROOT / "data" / "processed"
    data_transactions_dir: Path = PROJECT_ROOT / "data" / "transactions"
    artifacts_dir: Path = PROJECT_ROOT / "artifacts"
    experiments_dir: Path = PROJECT_ROOT / "artifacts" / "experiments"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
