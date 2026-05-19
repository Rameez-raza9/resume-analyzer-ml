"""
app/__init__.py — Application factory (create_app).

This pattern is standard in production Flask apps:
- One function builds and configures the app
- Blueprints register routes
- Services load once at startup
"""

import os
from pathlib import Path

from flask import Flask

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv():
        return False

from app.api.routes import api_bp
from app.config import get_config
from app.errors import register_error_handlers
from app.ml.loader import ModelLoader
from app.services.analysis_service import AnalysisService
from app.services.recommendation_service import RecommendationService
from app.services.skill_service import SkillService
from app.utils.logger import get_logger, setup_logging
from app.web.routes import web_bp

# Load .env from project root when present
load_dotenv()


def create_app() -> Flask:
    """
    Create and configure the Flask application.

    Returns:
        Configured Flask app ready for run.py or gunicorn
    """
    config = get_config()

    app = Flask(
        __name__,
        template_folder=str(Path(__file__).resolve().parent.parent / "templates"),
        static_folder=str(Path(__file__).resolve().parent.parent / "static"),
    )

    # Apply settings from config class
    app.config.from_mapping(
        SECRET_KEY=config.SECRET_KEY,
        DEBUG=config.DEBUG,
        MAX_CONTENT_LENGTH=config.MAX_CONTENT_LENGTH,
        ALLOWED_EXTENSIONS=config.ALLOWED_EXTENSIONS,
    )

    setup_logging(config.LOG_LEVEL, config.LOG_DIR, config.LOG_FILE)
    logger = get_logger(__name__)

    register_error_handlers(app)

    # --- ML loader (singleton, loaded once) ---
    model_loader = ModelLoader(config.MODEL_PATH, config.VECTORIZER_PATH)
    try:
        model_loader.load()
    except FileNotFoundError as err:
        logger.warning("%s", err)

    # --- Services ---
    skill_service = SkillService(config.SKILLS_FILE)
    recommendation_service = RecommendationService(config.JOBS_FILE)
    analysis_service = AnalysisService(
        model_loader,
        skill_service,
        recommendation_service,
    )

    # Store in app.extensions for route access
    app.extensions["model_loader"] = model_loader
    app.extensions["analysis_service"] = analysis_service

    # --- Blueprints ---
    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp)

    logger.info("Application created (env=%s)", os.getenv("FLASK_ENV", "development"))
    return app
