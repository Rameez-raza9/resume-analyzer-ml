"""
app/services/skill_service.py — Extract skills and suggest missing ones.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Set

from app.utils.logger import get_logger

logger = get_logger(__name__)


class SkillService:
    """
    Match resume text against a skill dictionary per job category.

    Beginner note: We search for whole words/phrases in lowercase text.
    """

    def __init__(self, skills_file: Path) -> None:
        self._skills_by_category: Dict[str, List[str]] = {}
        self._common_skills: List[str] = []
        self._load(skills_file)

    def _load(self, path: Path) -> None:
        if not path.exists():
            logger.warning("Skills file not found: %s", path)
            return
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self._common_skills = [s.lower() for s in data.pop("_common", [])]
        self._skills_by_category = {
            cat: [s.lower() for s in skills]
            for cat, skills in data.items()
        }

    def _all_skill_candidates(self, category: str) -> List[str]:
        """Skills for predicted category plus universal soft/tech skills."""
        cat_skills = self._skills_by_category.get(category, [])
        combined = list(dict.fromkeys(cat_skills + self._common_skills))
        return combined

    def _text_contains_skill(self, text_lower: str, skill: str) -> bool:
        """Word-boundary style match (handles multi-word skills like 'machine learning')."""
        pattern = r"\b" + re.escape(skill) + r"\b"
        return bool(re.search(pattern, text_lower))

    def extract_skills(self, resume_text: str, category: str) -> List[str]:
        """
        Find skills mentioned in the resume.

        Returns:
            Sorted list of matched skill names
        """
        text_lower = resume_text.lower()
        found: Set[str] = set()

        for skill in self._all_skill_candidates(category):
            if self._text_contains_skill(text_lower, skill):
                found.add(skill)

        return sorted(found)

    def expected_skill_count(self, category: str) -> int:
        """Number of skills defined for a category (for scoring)."""
        return len(self._skills_by_category.get(category, []))

    def missing_skills(
        self,
        resume_text: str,
        category: str,
        max_missing: int = 8,
    ) -> List[str]:
        """
        Skills expected for the category but not found in resume.

        Helps users know what to add to improve their profile.
        """
        text_lower = resume_text.lower()
        category_skills = self._skills_by_category.get(category, [])
        missing = []

        for skill in category_skills:
            if not self._text_contains_skill(text_lower, skill):
                missing.append(skill)
            if len(missing) >= max_missing:
                break

        return missing
