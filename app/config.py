from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    ai_api_key: str = ""
    ai_base_url: str = "https://api.x.ai/v1"
    ai_model: str = "grok-3"
    host: str = "127.0.0.1"
    port: int = 8010
    knowledge_path: Path = ROOT / "data" / "wifi_knowledge.json"


@lru_cache
def get_settings() -> Settings:
    return Settings()
