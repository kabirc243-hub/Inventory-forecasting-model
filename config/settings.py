from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Retail Inventory Forecasting"
    app_env: str = "development"
    data_backend: str = "csv"
    data_dir: Path = Path("data")
    artifact_dir: Path = Path("artifacts")
    database_url: str = "postgresql+psycopg://inventory:change-me@localhost:5432/inventory"
    ml_internal_api_key: str = "change-me"
    min_personalized_history_days: int = 60


settings = Settings()
