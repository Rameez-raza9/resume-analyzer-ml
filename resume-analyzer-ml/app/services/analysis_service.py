"""
app/services/analysis_service.py — Full resume analysis pipeline (orchestrator).

Runs: PDF text → ML category → skills → score → job recommendations.
"""

from typing import Any, Dict, Optional

from app.ml.loader import ModelLoader
from app.ml.predictor import predict_category
from app.services.recommendation_service import RecommendationService
from app.services.score_service import compute_resume_score
from app.services.skill_service import SkillService
from app.utils.pdf_extractor import extract_text_from_pdf_bytes


class AnalysisService:
    """
    Single entry point for all analysis features.

    Keeps routes thin — they only validate uploads and call analyze().
    """

    def __init__(
        self,
        model_loader: ModelLoader,
        skill_service: SkillService,
        recommendation_service: RecommendationService,
    ) -> None:
        self.model_loader = model_loader
        self.skill_service = skill_service
        self.recommendation_service = recommendation_service

    def analyze(self, pdf_bytes: bytes) -> Dict[str, Any]:
        """
        Run complete analysis on resume PDF bytes.

        Returns:
            Full result dict for API and legacy /predict response
        """
        raw_text = extract_text_from_pdf_bytes(pdf_bytes)
        model, vectorizer = self.model_loader.get_models()

        prediction = predict_category(raw_text, model, vectorizer)
        category = prediction["category"]
        confidence = prediction["confidence"]
        all_scores = prediction["all_scores"]

        skills_found = self.skill_service.extract_skills(raw_text, category)
        missing_skills = self.skill_service.missing_skills(raw_text, category)

        expected_count = self.skill_service.expected_skill_count(category)
        score_data = compute_resume_score(
            raw_text,
            category,
            confidence,
            skills_found,
            expected_count,
        )

        job_recommendations = self.recommendation_service.recommend_jobs(
            all_scores,
            category,
        )

        preview = raw_text[:300] + ("..." if len(raw_text) > 300 else "")

        return {
            "success": True,
            # Legacy fields (existing frontend)
            "category": category,
            "confidence": confidence,
            "all_scores": all_scores,
            "preview": preview,
            # New production features
            "resume_score": score_data["resume_score"],
            "resume_grade": score_data["resume_grade"],
            "score_breakdown": score_data["score_breakdown"],
            "skills_found": skills_found,
            "missing_skills": missing_skills,
            "job_recommendations": job_recommendations,
        }
