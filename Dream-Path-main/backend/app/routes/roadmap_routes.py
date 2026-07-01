"""
Roadmap routes – standalone roadmap generation endpoint.
"""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.services.analysis_service import CareerAnalysisService
from app.services.roadmap_service import RoadmapService

roadmap_bp = Blueprint("roadmap", __name__, url_prefix="/api/roadmap")


@roadmap_bp.post("/generate")
def generate_roadmap():
    """Generate a structured, week-by-week learning roadmap.

    Expects JSON body with at minimum:
    - ``dream_role``: target job title
    - ``skills``: current skills (to compute the gap)

    Optional:
    - ``timeline_weeks``: desired duration (default 16, range 8-36)

    The roadmap is generated using AI when available, with a deterministic
    template fallback.
    """
    payload = request.get_json(silent=True) or {}

    if not payload.get("dream_role"):
        return jsonify({"error": "dream_role is required."}), 400

    analysis = CareerAnalysisService().analyze(payload)
    roadmap = RoadmapService().build(analysis, payload)

    return jsonify({
        "roadmap": roadmap,
        "role": {
            "title": analysis["role"]["title"],
            "slug": analysis["role"]["slug"],
        },
        "skill_gap_summary": {
            "missing_count": len(analysis["skill_gap"]["missing_skills"]),
            "matched_count": len(analysis["skill_gap"]["matched_required_skills"]),
        },
    })
