from __future__ import annotations

from datetime import datetime, timezone

from app.db import get_db_safe
from app.utils.text import clamp, normalize_phrase, slugify


class ProgressTrackingService:
    def build(self, roadmap: dict, existing_record: dict | None = None):
        default_milestones = self._build_milestones_from_roadmap(roadmap)
        merged_milestones = self._merge_progress(default_milestones, (existing_record or {}).get("milestones", []))
        summary = self._summarize(merged_milestones)
        return {
            "summary": summary,
            "milestones": merged_milestones,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }

    def get_record(self, email: str, dream_role: str):
        db = get_db_safe()
        if db is None or not email:
            return None

        query = {
            "user_email": normalize_phrase(email),
            "dream_role": normalize_phrase(dream_role),
        }
        try:
            record = db.user_progress.find_one(query, {"_id": 0})
            if not record:
                return None
            updated_at = record.get("updated_at")
            if isinstance(updated_at, datetime):
                record["updated_at"] = updated_at.isoformat()
            return record
        except Exception:
            return None

    def save_record(self, payload: dict):
        db = get_db_safe()
        if db is None:
            return None, "MongoDB is required for progress tracking."

        email = normalize_phrase(payload.get("email", ""))
        dream_role = normalize_phrase(payload.get("dream_role", ""))
        milestones = payload.get("milestones") or []

        if not email or not dream_role:
            return None, "email and dream_role are required."
        if not isinstance(milestones, list) or not milestones:
            return None, "milestones must be a non-empty list."

        sanitized = []
        for index, milestone in enumerate(milestones):
            title = str(milestone.get("title", "")).strip()
            phase_title = str(milestone.get("phase_title", "")).strip()
            due_date = str(milestone.get("due_date", "")).strip()
            if not title:
                continue
            completed = bool(milestone.get("completed"))
            completed_at = milestone.get("completed_at") if completed else None
            if completed and not completed_at:
                completed_at = datetime.now(timezone.utc).isoformat()
            sanitized.append(
                {
                    "id": str(milestone.get("id") or slugify(f"{phase_title}-{title}-{index}")),
                    "title": title,
                    "phase_title": phase_title,
                    "due_date": due_date,
                    "focus": [str(item).strip() for item in (milestone.get("focus") or []) if str(item).strip()],
                    "completed": completed,
                    "completed_at": completed_at,
                }
            )

        if not sanitized:
            return None, "No valid milestones were provided."

        summary = self._summarize(sanitized)
        record = {
            "user_email": email,
            "dream_role": dream_role,
            "milestones": sanitized,
            "summary": summary,
            "updated_at": datetime.now(timezone.utc),
        }

        db.user_progress.update_one(
            {"user_email": email, "dream_role": dream_role},
            {"$set": record},
            upsert=True,
        )

        output = dict(record)
        output["updated_at"] = output["updated_at"].isoformat()
        return output, None

    def _build_milestones_from_roadmap(self, roadmap: dict):
        milestones = []
        for phase in roadmap.get("timeline", []):
            outcomes = phase.get("outcomes") or []
            for index, outcome in enumerate(outcomes):
                milestones.append(
                    {
                        "id": slugify(f"{phase['title']}-{index + 1}"),
                        "title": str(outcome),
                        "phase_title": phase["title"],
                        "due_date": phase.get("end_date", ""),
                        "focus": phase.get("focus", [])[:4],
                        "completed": False,
                        "completed_at": None,
                    }
                )
        return milestones

    def _merge_progress(self, defaults: list[dict], existing: list[dict]):
        existing_by_id = {str(item.get("id")): item for item in existing if item.get("id")}
        merged = []
        for milestone in defaults:
            saved = existing_by_id.get(milestone["id"], {})
            completed = bool(saved.get("completed"))
            merged.append(
                {
                    **milestone,
                    "completed": completed,
                    "completed_at": saved.get("completed_at") if completed else None,
                }
            )
        return merged

    def _summarize(self, milestones: list[dict]):
        total = len(milestones)
        completed = sum(1 for item in milestones if item.get("completed"))
        completion_percent = round(clamp((completed / max(total, 1)) * 100, 0, 100))
        next_item = next((item for item in milestones if not item.get("completed")), None)
        return {
            "completed": completed,
            "total": total,
            "completion_percent": completion_percent,
            "next_milestone": (next_item or {}).get("title", ""),
        }
