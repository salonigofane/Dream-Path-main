"""
Database Service – MongoDB CRUD operations for user profiles, analyses,
and other collections.  Keeps DB logic out of route handlers.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.db import get_db_safe
from app.utils.text import normalize_phrase


def get_user_profile(email: str) -> dict | None:
    """Fetch a user's full profile from MongoDB."""
    db = get_db_safe()
    if db is None or not email:
        return None

    user = db.users.find_one({"email": normalize_phrase(email)}, {"_id": 0, "password_hash": 0})
    if not user:
        return None
    for key in ("created_at", "updated_at"):
        if isinstance(user.get(key), datetime):
            user[key] = user[key].isoformat()

    return user


def update_user_profile(email: str, updates: dict) -> dict | None:
    """Update allowed profile fields for the user identified by *email*.

    Returns the updated profile or ``None`` if the user doesn't exist.
    """
    db = get_db_safe()
    if db is None or not email:
        return None

    email_norm = normalize_phrase(email)
    existing = db.users.find_one({"email": email_norm})
    if not existing:
        return None

    allowed_fields = {
        "name", "current_role", "experience_years", "education",
        "skills", "certifications", "interests", "bio",
        "dream_role", "timeline_weeks", "resume_text",
        "target_job_description", "experience_highlights",
    }

    safe_updates: dict[str, Any] = {}
    for key, value in updates.items():
        if key in allowed_fields:
            safe_updates[key] = value

    if not safe_updates:
        return get_user_profile(email)

    safe_updates["updated_at"] = datetime.now(timezone.utc)

    db.users.update_one({"email": email_norm}, {"$set": safe_updates})
    return get_user_profile(email)


def save_career_analysis(payload: dict, result: dict, user_email: str = "") -> None:
    """Persist a career analysis snapshot to MongoDB."""
    db = get_db_safe()
    if db is None:
        return

    record = {
        "dream_role": payload.get("dream_role"),
        "current_role": payload.get("current_role"),
        "user_email": normalize_phrase(user_email or payload.get("email", "")),
        "created_at": datetime.now(timezone.utc),
        "analysis": result.get("analysis"),
        "roadmap": result.get("roadmap"),
        "market_insights": result.get("market_insights"),
    }
    db.career_analyses.insert_one(record)


def get_analysis_history(email: str = "", limit: int = 8) -> list[dict]:
    """Return recent career analyses, optionally filtered by *email*."""
    db = get_db_safe()
    if db is None:
        return []

    query: dict = {}
    if email:
        query["user_email"] = normalize_phrase(email)

    records = list(
        db.career_analyses.find(query, {"_id": 0})
        .sort("created_at", -1)
        .limit(limit)
    )

    for record in records:
        if isinstance(record.get("created_at"), datetime):
            record["created_at"] = record["created_at"].isoformat()

    return records
