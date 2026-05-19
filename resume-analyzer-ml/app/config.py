"""
app/config.py — Application configuration from environment variables.

Copy .env.example to .env and adjust values for local development.
Production (Render/Docker) sets variables in the dashboard or compose file.
"""

import os
from pathlib import Path

# Project root = parent of the app/ package
BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    """Base configuration shared by all environments."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-change-me-in-production")
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"

    # Upload security
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_UPLOAD_MB", "5")) * 1024 * 1024
    ALLOWED_EXTENSIONS = {"pdf"}

    # ML artifact paths (train.py saves files here)
    MODEL_DIR = Path(os.getenv("MODEL_DIR", str(BASE_DIR / "models")))
    MODEL_PATH = MODEL_DIR / "model.pkl"
    VECTORIZER_PATH = MODEL_DIR / "vectorizer.pkl"

    # Reference data for skills and job titles
    DATA_DIR = BASE_DIR / "data"
    SKILLS_FILE = DATA_DIR / "skills_by_category.json"
    JOBS_FILE = DATA_DIR / "job_recommendations.json"

    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_DIR = Path(os.getenv("LOG_DIR", str(BASE_DIR / "logs")))
    LOG_FILE = LOG_DIR / "app.log"


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


def get_config() -> Config:
    """Pick config class based on FLASK_ENV."""
    env = os.getenv("FLASK_ENV", "development").lower()
    if env == "production":
        return ProductionConfig()
    return DevelopmentConfig()
