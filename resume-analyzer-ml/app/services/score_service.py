"""
app/services/score_service.py — Overall resume quality score (0–100).
"""

import re
from typing import Dict, List

# Section keywords that strong resumes often include
SECTION_KEYWORDS = [
    "experience",
    "education",
    "skills",
    "projects",
    "certification",
    "summary",
    "objective",
    "work history",
]


def compute_resume_score(
    resume_text: str,
    category: str,
    ml_confidence: float,
    skills_found: List[str],
    expected_skill_count: int,
) -> Dict:
    """
    Combine several signals into one beginner-friendly resume score.

    Weights:
        - 30% ML match confidence
        - 30% skill coverage for predicted role
        - 20% resume length (word count)
        - 20% presence of standard sections

    Returns:
        dict with resume_score (int) and score_breakdown (details for UI/report)
    """
    text_lower = resume_text.lower()
    word_count = len(resume_text.split())

    # ML confidence already 0–100
    ml_part = min(100.0, max(0.0, ml_confidence))

    # Skill coverage vs expected list size for category
    if expected_skill_count > 0:
        coverage = min(1.0, len(skills_found) / max(5, expected_skill_count * 0.5))
    else:
        coverage = min(1.0, len(skills_found) / 5.0)
    skill_part = coverage * 100

    # Length: ideal roughly 150–600 words for a resume
    if word_count < 80:
        length_part = 40.0
    elif word_count < 150:
        length_part = 70.0
    elif word_count <= 600:
        length_part = 100.0
    elif word_count <= 900:
        length_part = 85.0
    else:
        length_part = 70.0

    # Section keywords found
    sections_found = sum(1 for kw in SECTION_KEYWORDS if kw in text_lower)
    section_part = min(100.0, (sections_found / 4.0) * 100)

    total = (
        0.30 * ml_part
        + 0.30 * skill_part
        + 0.20 * length_part
        + 0.20 * section_part
    )
    resume_score = int(round(min(100, max(0, total))))

    # Letter grade for beginners
    if resume_score >= 85:
        grade = "A"
    elif resume_score >= 70:
        grade = "B"
    elif resume_score >= 55:
        grade = "C"
    else:
        grade = "D"

    return {
        "resume_score": resume_score,
        "resume_grade": grade,
        "score_breakdown": {
            "ml_match": round(ml_part, 1),
            "skill_coverage": round(skill_part, 1),
            "length": round(length_part, 1),
            "sections": round(section_part, 1),
            "word_count": word_count,
        },
    }
