"""
CatalogIQ — Member 4 Review & Chatbot Service Configuration
"""

import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "CatalogIQ Review & Chatbot Service"
    VERSION: str = "2.0.0"
    DEBUG: bool = True
    PORT: int = int(os.getenv("PORT", "8000"))
    HOST: str = os.getenv("HOST", "0.0.0.0")

    # Groq LLM Configuration
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    GROQ_API_URL: str = os.getenv("GROQ_API_URL", "https://api.groq.com/openai/v1/chat/completions")

    # Review & Risk Thresholds
    AUTO_APPROVE_CONFIDENCE_THRESHOLD: float = 0.75
    CRITICAL_RISK_CONFIDENCE_THRESHOLD: float = 0.50

    # Downstream Integration Endpoints (Members 1 & 2)
    ACTIVE_LEARNING_PIPELINE_URL: str = os.getenv("ACTIVE_LEARNING_PIPELINE_URL", "http://localhost:8001/feedback")
    CATALOG_PUBLISH_URL: str = os.getenv("CATALOG_PUBLISH_URL", "http://localhost:8002")

    # CORS
    CORS_ORIGINS: list[str] = ["*"]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
