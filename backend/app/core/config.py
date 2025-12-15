# app/core/config.py

from functools import lru_cache
from typing import List

from pydantic import AnyHttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # -------- FastAPI --------
    PROJECT_NAME: str = "OpsMind AI"
    API_V1_STR: str = "/api"

    # -------- Database -------
    DATABASE_URL: str

    # -------- JWT / Auth -----
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    # -------- Gemini ---------
    GEMINI_API_KEY: str | None = None
    GEMINI_EMBEDDING_MODEL: str = "text-embedding-004"

    # -------- Groq -----------
    GROQ_API_KEY: str
    GROQ_MODEL: str = "llama-3.1-8b-instant"

    # -------- CORS -----------
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",   # 🔥 THIS IS THE FIX
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
