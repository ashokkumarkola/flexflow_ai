import os

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from pydantic import validator, field_validator, AnyHttpUrl
from typing import List

class Settings(BaseSettings):

    PROJECT_NAME: str = "FlexFlow.AI"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Server
    HOST: str = "127.0.0.1"
    PORT: int = 8000

    # CORS
    ALLOWED_ORIGINS: list[str] = []
    
    # Database
    DATABASE_URL: str
    
    # Environment
    ENVIRONMENT: str = "dev"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
    )

# settings = Settings() # type: ignore

@lru_cache()
def get_settings():
    """Cached settings to avoid reading .env file repeatedly"""
    return Settings()


OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_URL     = "https://openrouter.ai/api/v1/chat/completions"
MODEL              = "openai/gpt-4o-mini"