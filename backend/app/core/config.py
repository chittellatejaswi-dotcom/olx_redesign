from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_INSECURE_DEFAULT_SECRET = "dev-only-insecure-secret-change-me-0123456789"  # noqa: S105


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: Literal["local", "test", "production"] = "local"

    opensearch_url: str = "http://localhost:9200"
    index_prefix: str = "askzo"

    jwt_secret: str = _INSECURE_DEFAULT_SECRET
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    cors_origins: list[str] = ["http://localhost:5173"]

    embedding_provider: Literal["fastembed", "hash"] = "fastembed"
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    embedding_dim: int = 384
    semantic_min_score: float = Field(default=0.78, ge=0, le=1)  # tuned for bge-small cosine similarity
    embedding_cache_dir: str = ".cache/fastembed"

    anthropic_api_url: str = "https://api.anthropic.com/v1/messages"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-5"

    seed_demo_data: bool = True
    max_image_bytes: int = 2 * 1024 * 1024

    @model_validator(mode="after")
    def _reject_insecure_secret_in_production(self) -> "Settings":
        if self.app_env == "production" and (
            self.jwt_secret == _INSECURE_DEFAULT_SECRET or len(self.jwt_secret) < 32
        ):
            raise ValueError("JWT_SECRET must be set to a random value of 32+ characters")
        return self

    def index_name(self, name: str) -> str:
        return f"{self.index_prefix}-{name}"


@lru_cache
def get_settings() -> Settings:
    return Settings()
