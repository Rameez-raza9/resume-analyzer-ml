"""
app/utils/text_cleaner.py — Normalize resume text for ML prediction.

Must match train.py cleaning so predictions stay accurate.
"""

import re


def clean_text(text: str) -> str:
    """
    Lowercase and keep only letters/spaces (same logic as training).

    Args:
        text: Raw resume text from PDF

    Returns:
        Cleaned string ready for TF-IDF vectorizer
    """
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text
