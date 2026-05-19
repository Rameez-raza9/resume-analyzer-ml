"""
app/api/routes.py — Production API endpoints (JSON).

Routes:
    GET  /api/v1/health     — Service health check
    POST /api/v1/analyze    — Full resume analysis (multipart PDF)
    POST /api/v1/report/pdf — Download PDF report (JSON body)
"""

from flask import Blueprint, current_app, jsonify, request, send_file
from io import BytesIO

from app.services.report_service import build_pdf_report
from app.utils.file_validator import validate_upload_file
from app.utils.logger import get_logger

logger = get_logger(__name__)

api_bp = Blueprint("api", __name__, url_prefix="/api/v1")


@api_bp.route("/health", methods=["GET"])
def health():
    """Check API and ML model status (used by Render/Docker health checks)."""
    loader = current_app.extensions.get("model_loader")
    model_ready = loader.is_ready if loader else False
    return jsonify(
        {
            "status": "ok",
            "service": "AI Resume Analyzer",
            "model_loaded": model_ready,
            "version": "1.0.0",
        }
    )


@api_bp.route("/analyze", methods=["POST"])
def analyze():
    """
    Analyze uploaded resume PDF — same result as legacy /predict plus new fields.
    """
    analysis_service = current_app.extensions["analysis_service"]
    loader = current_app.extensions["model_loader"]

    if not loader.is_ready:
        return jsonify(
            {
                "success": False,
                "error": "ML model not loaded. Run 'python train.py' first.",
            }
        ), 503

    try:
        file = request.files.get("resume")
        pdf_bytes, safe_name = validate_upload_file(
            file,
            current_app.config["ALLOWED_EXTENSIONS"],
            current_app.config["MAX_CONTENT_LENGTH"],
        )
        logger.info("API analyze request: %s", safe_name)
        result = analysis_service.analyze(pdf_bytes)
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    except FileNotFoundError as exc:
        return jsonify({"success": False, "error": str(exc)}), 503
    except Exception as exc:
        logger.exception("Analyze failed: %s", exc)
        return jsonify({"success": False, "error": "Analysis failed."}), 500


@api_bp.route("/report/pdf", methods=["POST"])
def report_pdf():
    """
    Generate PDF report from a previous analysis JSON payload.

    Send Content-Type: application/json with the analyze() response body.
    """
    data = request.get_json(silent=True)
    if not data or "category" not in data:
        return jsonify(
            {"success": False, "error": "Send analysis JSON in request body."}
        ), 400

    filename = request.args.get("filename", "resume.pdf")
    try:
        pdf_bytes = build_pdf_report(data, filename)
        return send_file(
            BytesIO(pdf_bytes),
            mimetype="application/pdf",
            as_attachment=True,
            download_name="resume_analysis_report.pdf",
        )
    except Exception as exc:
        logger.exception("PDF report failed: %s", exc)
        return jsonify({"success": False, "error": "Could not generate report."}), 500
