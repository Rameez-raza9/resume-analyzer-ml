"""
app/services/recommendation_service.py — Job title recommendations from ML scores.
"""

import json
from pathlib import Path
from typing import Dict, List

from app.utils.logger import get_logger

logger = get_logger(__name__)


class RecommendationService:
    """Map top ML categories to concrete job titles."""

    def __init__(self, jobs_file: Path) -> None:
        self._jobs_by_category: Dict[str, List[str]] = {}
        self._load(jobs_file)

    def _load(self, path: Path) -> None:
        if not path.exists():
            logger.warning("Job recommendations file not found: %s", path)
            return
        with open(path, "r", encoding="utf-8") as f:
            self._jobs_by_category = json.load(f)

    def recommend_jobs(
        self,
        all_scores: Dict[str, float],
        top_category: str,
        limit: int = 5,
    ) -> List[Dict]:
        """
        Build job recommendations from highest-scoring categories.

        Returns:
            List of {title, category, match_percent}
        """
        recommendations: List[Dict] = []
        seen_titles = set()

        # Sort categories by ML confidence
        ranked = sorted(all_scores.items(), key=lambda x: x[1], reverse=True)

        for category, match in ranked[:3]:
            titles = self._jobs_by_category.get(category, [])
            if not titles:
                # Fallback: use category name as a job title
                titles = [category]

            for title in titles:
                if title in seen_titles:
                    continue
                seen_titles.add(title)
                recommendations.append(
                    {
                        "title": title,
                        "category": category,
                        "match_percent": match,
                    }
                )
                if len(recommendations) >= limit:
                    return recommendations

        # Ensure at least one recommendation for predicted category
        if not recommendations and top_category:
            recommendations.append(
                {
                    "title": top_category,
                    "category": top_category,
                    "match_percent": all_scores.get(top_category, 0),
                }
            )

        return recommendations[:limit]
