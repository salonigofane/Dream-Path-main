"""
Legacy API blueprint – retains all original endpoints for backward compatibility
with the existing frontend, while the new modular routes (app/routes/) provide
the spec-compliant standalone endpoints.
"""

from __future__ import annotations

from datetime import datetime, timezone

from flask import Blueprint, jsonify, request

from app.db import get_db_safe
from app.services.analysis_service import CareerAnalysisService
from app.services.auth_service import authenticate_user, decode_token, register_user
from app.services.catalog_service import list_certifications, list_learning_resources, list_role_profiles
from app.services.db_service import get_analysis_history, save_career_analysis
from app.services.interview_service import InterviewQuestionService
from app.services.market_service import MarketInsightsService
from app.services.progress_service import ProgressTrackingService
from app.services.recommendation_service import RecommendationService
from app.services.resume_service import ResumeOptimizerService
from app.services.roadmap_service import RoadmapService
from app.utils.text import normalize_phrase

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.get("/health")
def health_check():
    return jsonify(
        {
            "status": "ok",
            "mongo_connected": get_db_safe() is not None,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )


@api_bp.get("/catalog/roles")
def roles_catalog():
    roles = [
        {"slug": role["slug"], "title": role["title"], "domain": role["domain"]}
        for role in list_role_profiles()
    ]
    return jsonify({"roles": roles})


@api_bp.get("/catalog/resources")
def resources_catalog():
    return jsonify({"resources": list_learning_resources()})


@api_bp.get("/catalog/certifications")
def certifications_catalog():
    return jsonify({"certifications": list_certifications()})


@api_bp.post("/auth/register")
def register():
    result, error = register_user(request.get_json(silent=True) or {})
    if error:
        return jsonify({"error": error}), 400
    return jsonify(result), 201


@api_bp.post("/auth/login")
def login():
    result, error = authenticate_user(request.get_json(silent=True) or {})
    if error:
        return jsonify({"error": error}), 401
    return jsonify(result)


@api_bp.post("/career/analyze")
def analyze_career():
    payload = request.get_json(silent=True) or {}
    if not payload.get("dream_role"):
        return jsonify({"error": "dream_role is required."}), 400

    analysis_service = CareerAnalysisService()
    roadmap_service = RoadmapService()
    recommendation_service = RecommendationService()
    resume_service = ResumeOptimizerService()
    interview_service = InterviewQuestionService()
    market_service = MarketInsightsService()
    progress_service = ProgressTrackingService()

    analysis = analysis_service.analyze(payload)
    roadmap = roadmap_service.build(analysis, payload)
    recommendations = recommendation_service.recommend(analysis)
    resume_optimization = resume_service.optimize(payload, analysis)
    interview_pack = interview_service.generate(payload, analysis)
    market_insights = market_service.build(analysis)

    user = _resolve_auth_user()
    email = normalize_phrase((user or {}).get("email") or payload.get("email", ""))
    existing_progress = progress_service.get_record(email, analysis["role"]["title"]) if email else None
    progress = progress_service.build(roadmap, existing_progress)

    result = {
        "analysis": analysis,
        "roadmap": roadmap,
        "recommendations": recommendations,
        "resume_optimization": resume_optimization,
        "interview_questions": interview_pack,
        "market_insights": market_insights,
        "progress": progress,
    }

    # Use db_service for persistence
    save_career_analysis(payload, result, user_email=email)

    return jsonify(result)


# NOTE: /resume/optimize and /interview/questions are now served by the
# modular blueprints in app/routes/ (resume_routes.py, interview_routes.py).
# The legacy /career/analyze mega-endpoint above still includes their logic.


@api_bp.get("/progress")
def get_progress():
    user = _resolve_auth_user()
    query_email = normalize_phrase(request.args.get("email", ""))
    email = query_email or normalize_phrase((user or {}).get("email", ""))
    dream_role = request.args.get("dream_role", "")

    if not email or not dream_role:
        return jsonify({"error": "email and dream_role are required."}), 400
    if user and query_email and query_email != normalize_phrase(user.get("email", "")):
        return jsonify({"error": "You can only access your own progress."}), 403

    record = ProgressTrackingService().get_record(email, dream_role)
    if not record:
        return jsonify({"progress": None})
    return jsonify({"progress": record})


@api_bp.post("/progress")
def save_progress():
    payload = request.get_json(silent=True) or {}
    user = _resolve_auth_user()

    provided_email = normalize_phrase(payload.get("email", ""))
    user_email = normalize_phrase((user or {}).get("email", ""))
    payload["email"] = provided_email or user_email

    if user and provided_email and provided_email != user_email:
        return jsonify({"error": "You can only update your own progress."}), 403

    result, error = ProgressTrackingService().save_record(payload)
    if error:
        return jsonify({"error": error}), 400
    return jsonify({"progress": result})


@api_bp.get("/history")
def analysis_history():
    user_email = normalize_phrase(request.args.get("email", ""))
    records = get_analysis_history(email=user_email)
    return jsonify({"records": records})


def _resolve_auth_user():
    auth_header = request.headers.get("Authorization", "")
    token = auth_header.replace("Bearer ", "").strip() if auth_header.startswith("Bearer ") else ""
    return decode_token(token) if token else None
