"""
app/errors.py — Global error handlers for consistent JSON responses.
"""

from flask import Flask, jsonify
from werkzeug.exceptions import RequestEntityTooLarge

from app.utils.logger import get_logger

logger = get_logger(__name__)


def register_error_handlers(app: Flask) -> None:
    """Attach handlers to the Flask app instance."""

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"success": False, "error": str(error.description)}), 400

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"success": False, "error": "Resource not found."}), 404

    @app.errorhandler(413)
    @app.errorhandler(RequestEntityTooLarge)
    def file_too_large(_error):
        max_mb = app.config.get("MAX_CONTENT_LENGTH", 5 * 1024 * 1024) // (1024 * 1024)
        return jsonify(
            {"success": False, "error": f"File too large. Maximum size is {max_mb} MB."}
        ), 413

    @app.errorhandler(500)
    def internal_error(error):
        logger.exception("Unhandled server error: %s", error)
        return jsonify(
            {"success": False, "error": "Internal server error. Please try again later."}
        ), 500

    @app.errorhandler(ValueError)
    def value_error(error):
        return jsonify({"success": False, "error": str(error)}), 400
