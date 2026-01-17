"""Application configuration."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Hugging Face
    hf_token: str = ""
    
    # Model settings
    model_id: str = "google/medgemma-1.5-4b-it"
    use_quantization: bool = False
    max_new_tokens: int = 512
    
    # Server settings
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000
    
    # Database
    database_url: str = "sqlite+aiosqlite:///./data/medgemma.db"
    
    # CORS
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    
    # Debug
    debug: bool = True
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
