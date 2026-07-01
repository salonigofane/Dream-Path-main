"""
Interview routes – standalone interview question generation endpoint.
"""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.services.analysis_service import CareerAnalysisService
from app.services.interview_service import InterviewQuestionService

interview_bp = Blueprint("interview", __name__, url_prefix="/api/interview")


@interview_bp.get("/generate")
def generate_interview_questions():
    """Generate role-specific behavioral and technical interview questions.

    Accepts query parameters:
    - ``dream_role`` (required): target job title
    - ``experience_level``: e.g. "junior", "mid", "senior"
    - ``technologies``: comma-separated list of technologies to focus on
    - ``skills``: comma-separated current skills (for gap context)

    Returns categorised question objects with hint/answer keys.
    """
    dream_role = request.args.get("dream_role", "")
    if not dream_role:
        return jsonify({"error": "dream_role query parameter is required."}), 400

    skills_raw = request.args.get("skills", "")
    techs_raw = request.args.get("technologies", "")

    payload = {
        "dream_role": dream_role,
        "skills": [s.strip() for s in skills_raw.split(",") if s.strip()] if skills_raw else [],
        "experience_level": request.args.get("experience_level", ""),
        "technologies": [t.strip() for t in techs_raw.split(",") if t.strip()] if techs_raw else [],
        "current_role": request.args.get("current_role", ""),
        "experience_years": request.args.get("experience_years", "0"),
        "education": request.args.get("education", ""),
    }

    analysis = CareerAnalysisService().analyze(payload)
    result = InterviewQuestionService().generate(payload, analysis)

    return jsonify(result)
