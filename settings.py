from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    api_key: SecretStr | None = None
    log_level: str = "INFO"
    model_path: str = "laptop_model.joblib"
    api_url: str = "http://127.0.0.1:8000"


def get_settings():
    return Settings()
