"""
app/utils/file_validator.py — Secure upload validation (extension + PDF magic bytes).
"""

from typing import Optional, Set, Tuple
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from app.utils.logger import get_logger

logger = get_logger(__name__)

# PDF files start with %PDF (bytes 25 50 44 46)
PDF_MAGIC = b"%PDF"


def allowed_extension(filename: str, allowed: Set[str]) -> bool:
    """Check file extension against whitelist (e.g. pdf only)."""
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in allowed


def is_valid_pdf_content(file_bytes: bytes) -> bool:
    """Verify content looks like a real PDF (not renamed .exe/.txt)."""
    if len(file_bytes) < 4:
        return False
    return file_bytes[:4] == PDF_MAGIC


def validate_upload_file(
    file: Optional[FileStorage],
    allowed_extensions: Set[str],
    max_size: int,
) -> Tuple[bytes, str]:
    """
    Validate Flask uploaded file and return safe bytes + sanitized name.

    Returns:
        (file_bytes, secure_filename)

    Raises:
        ValueError: With user-friendly message for API/UI
    """
    if file is None:
        raise ValueError("No file uploaded.")

    if not file.filename or file.filename.strip() == "":
        raise ValueError("No file selected.")

    if not allowed_extension(file.filename, allowed_extensions):
        raise ValueError("Invalid file type. Only PDF files are allowed.")

    safe_name = secure_filename(file.filename)
    file_bytes = file.read()

    if len(file_bytes) == 0:
        raise ValueError("The uploaded file is empty.")

    if len(file_bytes) > max_size:
        mb = max_size // (1024 * 1024)
        raise ValueError(f"File too large. Maximum size is {mb} MB.")

    if not is_valid_pdf_content(file_bytes):
        logger.warning("Rejected upload: invalid PDF magic bytes for %s", safe_name)
        raise ValueError("File content is not a valid PDF.")

    return file_bytes, safe_name
