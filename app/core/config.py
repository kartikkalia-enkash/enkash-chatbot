"""
Application configuration management.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "Enkash API Documentation Chatbot"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Google Gemini
    GOOGLE_API_KEY: str
    GEMINI_MODEL: str = "gemini-pro"
    TEMPERATURE: float = 0.7
    MAX_TOKENS: int = 2048

    # Pinecone
    PINECONE_API_KEY: str
    PINECONE_ENVIRONMENT: str = "gcp-starter"
    PINECONE_INDEX_NAME: str = "enkash-docs"

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./enkash_chatbot.db"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Vector Store
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    TOP_K_RESULTS: int = 5

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
