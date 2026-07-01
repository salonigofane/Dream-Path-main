from __future__ import annotations

import json
from datetime import date, timedelta

from flask import current_app

from app.services.ai_provider import AITextProvider
from app.utils.text import clamp


class RoadmapService:
    def __init__(self):
        self.ai_provider = AITextProvider()

    def build(self, analysis: dict, payload: dict):
        role = analysis["role"]
        missing_skills = [item["skill"] for item in analysis["skill_gap"]["missing_skills"]]
        strengths = analysis["strengths"]
        total_weeks = int(payload.get("timeline_weeks") or current_app.config["DEFAULT_ROADMAP_WEEKS"])
        total_weeks = int(clamp(total_weeks, 8, 36))

        # Try AI-powered roadmap generation first
        ai_roadmap = self._generate_ai_roadmap(role["title"], missing_skills, strengths, total_weeks)
        if ai_roadmap:
            return ai_roadmap

        # Fallback: template-based roadmap
        return self._build_template_roadmap(role, missing_skills, strengths, total_weeks)

    def _generate_ai_roadmap(self, role_title, missing_skills, strengths, total_weeks):
        """Generate a structured roadmap using AI."""
        skills_str = ", ".join(missing_skills[:8]) if missing_skills else "core role competencies"
        strengths_str = ", ".join(strengths[:5]) if strengths else "foundational knowledge"

        system_prompt = (
            "Act as a career counselor. Create a structured learning roadmap. "
            f"The roadmap should span {total_weeks} weeks divided into 4 phases. "
            "STRICTLY output raw valid JSON ONLY. Do NOT use markdown code fences (```json or ```). "
            "Do NOT include any explanations, greetings, or additional text before or after the JSON. "
            "The JSON must be an object with a 'phases' array. Each phase object must have exactly: "
            "'title' (string), 'weeks' (integer), 'focus' (array of 3-5 skill strings), "
            "'outcomes' (array of exactly 3 actionable outcome strings). "
            "The sum of all phase 'weeks' MUST equal the total weeks."
        )
        user_prompt = (
            f"Target role: {role_title}\n"
            f"Total weeks: {total_weeks}\n"
            f"Missing skills to address: {skills_str}\n"
            f"Current strengths: {strengths_str}\n"
            "Create a progressive 4-phase roadmap from foundations to job applications."
        )

        ai_result = self.ai_provider.generate(system_prompt, user_prompt, max_output_tokens=800)
        if not ai_result:
            return None

        try:
            # Strip markdown fences if present
            cleaned = ai_result.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned[3:]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]
                cleaned = cleaned.strip()

            parsed = json.loads(cleaned)
            phases = parsed.get("phases") if isinstance(parsed, dict) else parsed
            if not isinstance(phases, list) or len(phases) < 2:
                return None

            # Validate and normalise phase structure
            validated_phases = []
            for phase in phases:
                if not isinstance(phase, dict) or "title" not in phase:
                    return None
                validated_phases.append({
                    "title": str(phase["title"]),
                    "weeks": int(phase.get("weeks", max(2, total_weeks // len(phases)))),
                    "focus": [str(f) for f in (phase.get("focus") or [])],
                    "outcomes": [str(o) for o in (phase.get("outcomes") or [])][:4],
                })

            # Adjust week totals to match requested duration
            week_sum = sum(p["weeks"] for p in validated_phases)
            if week_sum != total_weeks and validated_phases:
                diff = total_weeks - week_sum
                validated_phases[-1]["weeks"] = max(1, validated_phases[-1]["weeks"] + diff)

            # Build timeline with dates
            base_date = date.today()
            timeline = []
            week_cursor = 0
            for phase in validated_phases:
                start_date = base_date + timedelta(weeks=week_cursor)
                end_date = start_date + timedelta(weeks=phase["weeks"]) - timedelta(days=1)
                timeline.append({
                    "title": phase["title"],
                    "start_week": week_cursor + 1,
                    "end_week": week_cursor + phase["weeks"],
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "focus": phase["focus"],
                    "outcomes": phase["outcomes"],
                })
                week_cursor += phase["weeks"]

            return {
                "duration_weeks": total_weeks,
                "timeline": timeline,
                "calendar_events": self._build_calendar_events(base_date, timeline, [], role_title),
                "ai_generated": True,
            }

        except (json.JSONDecodeError, TypeError, KeyError, ValueError):
            return None

    def _build_template_roadmap(self, role, missing_skills, strengths, total_weeks):
        """Deterministic template-based roadmap (original logic, used as fallback)."""
        foundation_skills = missing_skills[: max(2, len(missing_skills) // 3)] or role["required_skills"][:3]
        build_skills = missing_skills[len(foundation_skills) : len(foundation_skills) + 3] or role["required_skills"][3:6]
        polish_skills = missing_skills[len(foundation_skills) + len(build_skills) :] or role["optional_skills"][:3]

        foundation_weeks = max(2, total_weeks // 4)
        build_weeks = max(2, total_weeks // 3)
        proof_weeks = max(2, total_weeks // 4)
        launch_weeks = max(2, total_weeks - (foundation_weeks + build_weeks + proof_weeks))

        base_date = date.today()
        phase_specs = [
            {
                "title": "Foundation Sprint",
                "weeks": foundation_weeks,
                "focus": foundation_skills,
                "outcomes": [
                    "Close the most critical knowledge gaps",
                    "Complete at least one guided learning track",
                    "Create concise study notes and flash revision prompts",
                ],
            },
            {
                "title": "Build and Practice",
                "weeks": build_weeks,
                "focus": build_skills,
                "outcomes": [
                    "Ship portfolio artifacts that reflect the target role",
                    "Practice implementation with deadlines",
                    "Document tradeoffs and technical choices",
                ],
            },
            {
                "title": "Proof of Work",
                "weeks": proof_weeks,
                "focus": polish_skills or role["sample_projects"][:2],
                "outcomes": [
                    "Publish polished projects and case studies",
                    "Refine GitHub, resume, and role narrative",
                    "Collect peer or mentor feedback",
                ],
            },
            {
                "title": "Launch Window",
                "weeks": launch_weeks,
                "focus": ["Resume Optimization", "Mock Interviews", "Applications", "Networking"],
                "outcomes": [
                    "Run targeted application cycles",
                    "Prepare interview stories and technical drills",
                    "Track weekly outreach and response metrics",
                ],
            },
        ]

        timeline = []
        week_cursor = 0
        for phase in phase_specs:
            start_date = base_date + timedelta(weeks=week_cursor)
            end_date = start_date + timedelta(weeks=phase["weeks"]) - timedelta(days=1)
            timeline.append(
                {
                    "title": phase["title"],
                    "start_week": week_cursor + 1,
                    "end_week": week_cursor + phase["weeks"],
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "focus": phase["focus"],
                    "outcomes": phase["outcomes"],
                }
            )
            week_cursor += phase["weeks"]

        return {
            "duration_weeks": total_weeks,
            "timeline": timeline,
            "calendar_events": self._build_calendar_events(base_date, timeline, strengths, role["title"]),
            "ai_generated": False,
        }

    def _build_calendar_events(self, base_date, timeline, strengths, role_title):
        events = []
        for phase in timeline:
            events.append(
                {
                    "date": phase["start_date"],
                    "title": f"{phase['title']} kickoff",
                    "description": f"Start the {phase['title'].lower()} for the {role_title} roadmap.",
                }
            )
            start_date = date.fromisoformat(phase["start_date"])
            end_date = date.fromisoformat(phase["end_date"])
            midpoint = start_date + (end_date - start_date) / 2
            events.append(
                {
                    "date": midpoint.isoformat(),
                    "title": f"{phase['title']} review",
                    "description": f"Check progress on {', '.join(phase['focus'][:3])}.",
                }
            )

        if strengths:
            events.append(
                {
                    "date": (base_date + timedelta(days=10)).isoformat(),
                    "title": "Portfolio checkpoint",
                    "description": f"Showcase your current strengths in {', '.join(strengths[:3])} through a mini case study.",
                }
            )
        return events
