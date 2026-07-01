"""
User profile routes – GET/PUT for user profile data.
"""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.services.auth_service import decode_token
from app.services.db_service import get_user_profile, update_user_profile
from app.utils.text import normalize_phrase

profile_bp = Blueprint("profile", __name__, url_prefix="/api/user")


def _resolve_auth_user():
    """Extract the authenticated user from the Authorization header."""
    auth_header = request.headers.get("Authorization", "")
    token = auth_header.replace("Bearer ", "").strip() if auth_header.startswith("Bearer ") else ""
    return decode_token(token) if token else None


@profile_bp.get("/profile")
def get_profile():
    """Retrieve the authenticated user's profile.

    Optionally accepts ``?email=...`` query param (must match the token's email).
    """
    user = _resolve_auth_user()
    query_email = normalize_phrase(request.args.get("email", ""))
    email = query_email or normalize_phrase((user or {}).get("email", ""))

    if not email:
        return jsonify({"error": "email is required (via auth token or query param)."}), 400

    # Security: only allow users to fetch their own profile
    if user and query_email and query_email != normalize_phrase(user.get("email", "")):
        return jsonify({"error": "You can only access your own profile."}), 403

    profile = get_user_profile(email)
    if profile is None:
        return jsonify({"error": "Profile not found."}), 404

    return jsonify({"profile": profile})


@profile_bp.put("/profile")
def put_profile():
    """Update the authenticated user's profile fields.

    Accepts JSON body with any combination of allowed profile fields:
    name, current_role, experience_years, education, skills, certifications,
    interests, bio, dream_role, timeline_weeks, resume_text,
    target_job_description, experience_highlights.
    """
    user = _resolve_auth_user()
    payload = request.get_json(silent=True) or {}

    provided_email = normalize_phrase(payload.get("email", ""))
    user_email = normalize_phrase((user or {}).get("email", ""))
    email = provided_email or user_email

    if not email:
        return jsonify({"error": "email is required (via auth token or request body)."}), 400

    # Security: only allow users to update their own profile
    if user and provided_email and provided_email != user_email:
        return jsonify({"error": "You can only update your own profile."}), 403

    updated = update_user_profile(email, payload)
    if updated is None:
        return jsonify({"error": "Profile not found. Register first."}), 404

    return jsonify({"profile": updated})
