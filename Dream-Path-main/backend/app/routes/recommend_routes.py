"""
Recommendation routes – resource, certification, and project recommendations.
"""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.services.analysis_service import CareerAnalysisService
from app.services.recommendation_service import RecommendationService

recommend_bp = Blueprint("recommend", __name__, url_prefix="/api/recommend")


@recommend_bp.get("/resources")
def recommend_resources():
    """Fetch courses, project ideas, and certifications based on skill gap.

    Accepts query parameters:
    - ``dream_role`` (required): target job title
    - ``skills``: comma-separated current skills

    Returns ranked learning resources, certifications, project blueprints,
    and mentorship tracks.
    """
    dream_role = request.args.get("dream_role", "")
    if not dream_role:
        return jsonify({"error": "dream_role query parameter is required."}), 400

    # Build a payload from query params for the analysis service
    skills_raw = request.args.get("skills", "")
    payload = {
        "dream_role": dream_role,
        "skills": [s.strip() for s in skills_raw.split(",") if s.strip()] if skills_raw else [],
        "current_role": request.args.get("current_role", ""),
        "experience_years": request.args.get("experience_years", "0"),
        "education": request.args.get("education", ""),
    }

    analysis = CareerAnalysisService().analyze(payload)
    recommendations = RecommendationService().recommend(analysis)

    return jsonify({
        "recommendations": recommendations,
        "role": {
            "title": analysis["role"]["title"],
            "slug": analysis["role"]["slug"],
        },
    })
