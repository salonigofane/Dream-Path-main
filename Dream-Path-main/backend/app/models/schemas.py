"""
Data schemas / validation helpers for MongoDB documents.

These are lightweight schema definitions – not full ORM models – used to
validate and sanitise data before it reaches the database.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


# ---------------------------------------------------------------------------
# User profile schema
# ---------------------------------------------------------------------------

USER_SCHEMA_DEFAULTS = {
    "name": "",
    "email": "",
    "current_role": "",
    "experience_years": 0,
    "education": "",
    "skills": [],
    "certifications": [],
    "interests": [],
    "bio": "",
    "dream_role": "",
    "timeline_weeks": 16,
    "resume_text": "",
    "target_job_description": "",
    "experience_highlights": [],
}


def validate_user_profile(data: dict) -> dict:
    """Return a sanitised user profile dict, filling in missing defaults."""
    profile: dict[str, Any] = {}
    for key, default in USER_SCHEMA_DEFAULTS.items():
        value = data.get(key, default)
        if isinstance(default, list) and isinstance(value, str):
            value = [item.strip() for item in value.split(",") if item.strip()]
        if isinstance(default, int) and not isinstance(value, int):
            try:
                value = int(value)
            except (ValueError, TypeError):
                value = default
        profile[key] = value
    return profile


# ---------------------------------------------------------------------------
# Career analysis result schema
# ---------------------------------------------------------------------------

ANALYSIS_RESULT_FIELDS = {
    "analysis", "roadmap", "recommendations",
    "resume_optimization", "interview_questions",
    "market_insights", "progress",
}


def validate_analysis_result(data: dict) -> dict:
    """Ensure all expected top-level keys exist in an analysis result."""
    result: dict[str, Any] = {}
    for field in ANALYSIS_RESULT_FIELDS:
        result[field] = data.get(field)
    return result


# ---------------------------------------------------------------------------
# Progress milestone schema
# ---------------------------------------------------------------------------

def validate_milestone(milestone: dict, index: int = 0) -> dict | None:
    """Validate and sanitise a single progress milestone.

    Returns ``None`` if the milestone is invalid (no title).
    """
    title = str(milestone.get("title", "")).strip()
    if not title:
        return None

    phase_title = str(milestone.get("phase_title", "")).strip()
    due_date = str(milestone.get("due_date", "")).strip()
    completed = bool(milestone.get("completed"))
    completed_at = milestone.get("completed_at") if completed else None
    if completed and not completed_at:
        completed_at = datetime.now(timezone.utc).isoformat()

    slug_base = f"{phase_title}-{title}-{index}".lower()
    default_id = "".join(c if c.isalnum() or c == "-" else "-" for c in slug_base).strip("-")

    return {
        "id": str(milestone.get("id") or default_id),
        "title": title,
        "phase_title": phase_title,
        "due_date": due_date,
        "focus": [str(f).strip() for f in (milestone.get("focus") or []) if str(f).strip()],
        "completed": completed,
        "completed_at": completed_at,
    }
