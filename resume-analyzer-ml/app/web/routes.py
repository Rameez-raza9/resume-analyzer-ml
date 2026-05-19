"""
app/web/routes.py — Web UI and backward-compatible /predict endpoint.

Existing frontend uses POST /predict — we keep it working unchanged.
"""

from flask import Blueprint, current_app, jsonify, render_template, request

from app.utils.file_validator import validate_upload_file
from app.utils.logger import get_logger

logger = get_logger(__name__)

web_bp = Blueprint("web", __name__)


@web_bp.route("/")
def index():
    """Main upload page."""
    return render_template("index.html")


@web_bp.route("/predict", methods=["POST"])
def predict_legacy():
    """
    Legacy endpoint used by static/script.js.

    Returns original fields + new analysis fields for upgraded UI.
    """
    analysis_service = current_app.extensions["analysis_service"]
    loader = current_app.extensions["model_loader"]

    if not loader.is_ready:
        return jsonify(
            {
                "success": False,
                "error": "ML model not loaded. Run 'python train.py' on the server.",
            }
        ), 503

    try:
        file = request.files.get("resume")
        pdf_bytes, safe_name = validate_upload_file(
            file,
            current_app.config["ALLOWED_EXTENSIONS"],
            current_app.config["MAX_CONTENT_LENGTH"],
        )
        logger.info("Predict request: %s", safe_name)
        result = analysis_service.analyze(pdf_bytes)
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    except Exception as exc:
        logger.exception("Predict failed: %s", exc)
        return jsonify({"success": False, "error": "Server error during analysis."}), 500
