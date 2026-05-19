"""
app/utils/pdf_extractor.py — Extract plain text from uploaded PDF bytes.
"""

from io import BytesIO

from PyPDF2 import PdfReader

from app.utils.logger import get_logger

logger = get_logger(__name__)


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    """
    Read all pages and join text.

    Args:
        pdf_bytes: Raw file content

    Returns:
        Combined text from every page

    Raises:
        ValueError: If PDF cannot be read or has no extractable text
    """
    try:
        reader = PdfReader(BytesIO(pdf_bytes))
    except Exception as exc:
        logger.warning("PDF read failed: %s", exc)
        raise ValueError(f"Could not read PDF file: {exc}") from exc

    pages_text = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            pages_text.append(page_text)

    full_text = " ".join(pages_text).strip()
    if not full_text:
        raise ValueError(
            "No text found in PDF. The file may be scanned images only. "
            "Use a text-based PDF resume."
        )

    return full_text
