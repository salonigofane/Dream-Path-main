from __future__ import annotations

from datetime import datetime, timezone

from app.data.market import MARKET_LIBRARY
from app.db import get_db_safe
from app.utils.text import clamp, unique_list


class MarketInsightsService:
    def build(self, analysis: dict):
        role = analysis["role"]
        signal = self._resolve_market_signal(role["slug"])
        missing_skills = [item["skill"] for item in analysis["skill_gap"]["missing_skills"]]
        readiness_score = analysis["scores"]["readiness_score"]

        high_signal_skills = [
            keyword
            for keyword in signal["trend_keywords"]
            if keyword.lower() in {skill.lower() for skill in missing_skills + role["required_skills"]}
        ]
        if not high_signal_skills:
            high_signal_skills = signal["trend_keywords"][:4]

        opportunity_score = round(clamp(signal["demand_index"] * 0.62 + readiness_score * 0.38, 0, 100))
        if opportunity_score >= 80:
            opportunity_label = "High Opportunity"
        elif opportunity_score >= 60:
            opportunity_label = "Growing Opportunity"
        else:
            opportunity_label = "Build Momentum"

        if len(high_signal_skills) >= 2:
            portfolio_action = f"Prioritize portfolio work around {high_signal_skills[0]} and {high_signal_skills[1]}."
        elif len(high_signal_skills) == 1:
            portfolio_action = f"Prioritize portfolio work around {high_signal_skills[0]}."
        else:
            portfolio_action = "Prioritize portfolio work around core role skills."

        action_plan = unique_list(
            [
                portfolio_action,
                f"Target applications in {', '.join(signal['top_locations'][:2])} while maintaining remote opportunities.",
                "Update resume and LinkedIn with measurable outcomes and role-aligned keywords.",
                "Run weekly interview drills focused on system and project storytelling.",
            ]
        )

        return {
            "opportunity_score": opportunity_score,
            "opportunity_label": opportunity_label,
            "demand_index": signal["demand_index"],
            "growth_percent": signal["growth_percent"],
            "remote_share_percent": signal["remote_share_percent"],
            "salary_inr_lpa": signal["salary_inr_lpa"],
            "salary_usd": signal["salary_usd"],
            "top_locations": signal["top_locations"],
            "trend_keywords": signal["trend_keywords"],
            "high_signal_skills": high_signal_skills,
            "hiring_signals": signal["hiring_signals"],
            "action_plan": action_plan,
            "refreshed_at": datetime.now(timezone.utc).isoformat(),
        }

    def _resolve_market_signal(self, role_slug: str):
        for signal in self._list_market_signals():
            if signal["slug"] == role_slug:
                return signal
        return MARKET_LIBRARY[0]

    def _list_market_signals(self):
        db = get_db_safe()
        if db is None:
            return MARKET_LIBRARY
        try:
            signals = list(db.market_signals.find({}, {"_id": 0}))
            return signals or MARKET_LIBRARY
        except Exception:
            return MARKET_LIBRARY
