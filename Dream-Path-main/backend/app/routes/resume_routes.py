"""
Resume routes – standalone resume optimization endpoint.
"""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.services.analysis_service import CareerAnalysisService
from app.services.resume_service import ResumeOptimizerService

resume_bp = Blueprint("resume", __name__, url_prefix="/api/resume")


@resume_bp.post("/optimize")
def optimize_resume():
    """Upload resume text & job description. Returns ATS match score & AI suggestions.

    Expects JSON body with:
    - ``dream_role`` (required): target job title
    - ``resume_text``: the user's current resume as plain text
    - ``target_job_description``: the specific job description text
    - ``experience_highlights``: array of experience bullet points
    - ``skills``: current skills (for gap context)

    Returns ATS score (0-100), missing keywords, and AI-rewritten bullets.
    """
    payload = request.get_json(silent=True) or {}

    if not payload.get("dream_role"):
        return jsonify({"error": "dream_role is required."}), 400

    analysis = CareerAnalysisService().analyze(payload)
    result = ResumeOptimizerService().optimize(payload, analysis)

    return jsonify(result)
