"""
Analysis routes – standalone skill-gap analysis endpoint.
"""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.services.analysis_service import CareerAnalysisService

analysis_bp = Blueprint("analysis", __name__, url_prefix="/api/analysis")


@analysis_bp.post("/skill-gap")
def skill_gap():
    """Compare current skills vs dream job requirements.

    Expects JSON body with at minimum:
    - ``dream_role``: target job title
    - ``skills``: array or comma-separated string of current skills

    Returns missing skills, matched skills, and match percentage.
    """
    payload = request.get_json(silent=True) or {}

    if not payload.get("dream_role"):
        return jsonify({"error": "dream_role is required."}), 400

    analysis = CareerAnalysisService().analyze(payload)

    return jsonify({
        "skill_gap": analysis["skill_gap"],
        "scores": analysis["scores"],
        "role": {
            "title": analysis["role"]["title"],
            "slug": analysis["role"]["slug"],
            "domain": analysis["role"]["domain"],
        },
        "strengths": analysis["strengths"],
        "focus_areas": analysis["focus_areas"],
        "summary": analysis["summary"],
    })
