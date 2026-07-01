from __future__ import annotations

from app.services.ai_provider import AITextProvider
from app.services.catalog_service import resolve_role_profile
from app.services.nlp_service import (
    fuzzy_match_skill,
    tfidf_cosine_similarity,
)
from app.utils.text import clamp, normalize_list_input, normalize_phrase, unique_list


EDUCATION_SCORES = {
    "high school": 0.35,
    "diploma": 0.5,
    "bachelor": 0.75,
    "bachelors": 0.75,
    "master": 0.9,
    "masters": 0.9,
    "phd": 1.0,
}


class CareerAnalysisService:
    def __init__(self):
        self.ai_provider = AITextProvider()

    def analyze(self, payload: dict):
        role_profile = resolve_role_profile(payload.get("dream_role", ""))
        user_skills = normalize_list_input(payload.get("skills"))
        certifications = normalize_list_input(payload.get("certifications"))
        interests = normalize_list_input(payload.get("interests"))

        matched_required = []
        missing_required = []
        for index, skill in enumerate(role_profile["required_skills"]):
            # Use fuzzywuzzy-backed matching via nlp_service
            if fuzzy_match_skill(skill, user_skills):
                matched_required.append(skill)
            else:
                priority = "High" if index < max(3, len(role_profile["required_skills"]) // 2) else "Medium"
                missing_required.append(
                    {
                        "skill": skill,
                        "priority": priority,
                        "reason": f"{skill} appears in the core competency stack for {role_profile['title']}.",
                    }
                )

        matched_optional = [skill for skill in role_profile["optional_skills"] if fuzzy_match_skill(skill, user_skills)]
        recommended_next = [item["skill"] for item in missing_required[:5]]

        skill_match_score = len(matched_required) / max(len(role_profile["required_skills"]), 1)
        experience_years = _coerce_float(payload.get("experience_years"), default=0)
        experience_target = float(role_profile.get("experience_target", 2))
        experience_score = clamp(experience_years / max(experience_target, 1), 0, 1)

        education = normalize_phrase(payload.get("education", ""))
        education_score = max(
            [score for keyword, score in EDUCATION_SCORES.items() if keyword in education] or [0.5]
        )

        certification_matches = [
            cert
            for cert in certifications
            if fuzzy_match_skill(cert, role_profile.get("certifications", []))
        ]
        certification_score = clamp(len(certification_matches) / 2, 0, 1)

        # Use scikit-learn TF-IDF for market alignment scoring
        profile_summary = " ".join(
            unique_list(
                [
                    payload.get("current_role", ""),
                    payload.get("bio", ""),
                    " ".join(user_skills),
                    " ".join(interests),
                ]
            )
        )
        role_summary = " ".join(
            [
                role_profile["title"],
                role_profile["description"],
                " ".join(role_profile["required_skills"]),
                " ".join(role_profile["optional_skills"]),
            ]
        )
        market_alignment_score = tfidf_cosine_similarity(profile_summary, role_summary)

        readiness_score = round(
            (
                skill_match_score * 0.52
                + experience_score * 0.2
                + education_score * 0.13
                + certification_score * 0.1
                + market_alignment_score * 0.05
            )
            * 100
        )

        strengths = unique_list(matched_required[:6] + matched_optional[:3] + certification_matches)
        focus_areas = unique_list(recommended_next + role_profile["optional_skills"][:2])[:6]

        return {
            "role": role_profile,
            "current_profile": {
                "current_role": payload.get("current_role", ""),
                "experience_years": experience_years,
                "education": payload.get("education", ""),
                "skills": user_skills,
                "certifications": certifications,
                "interests": interests,
            },
            "scores": {
                "readiness_score": readiness_score,
                "skill_match_score": round(skill_match_score * 100),
                "experience_score": round(experience_score * 100),
                "market_alignment_score": round(market_alignment_score * 100),
            },
            "strengths": strengths,
            "focus_areas": focus_areas,
            "skill_gap": {
                "matched_required_skills": matched_required,
                "matched_optional_skills": matched_optional,
                "missing_skills": missing_required,
                "recommended_next_skills": recommended_next,
            },
            "summary": self._build_summary(role_profile, readiness_score, strengths, recommended_next),
        }

    def _build_summary(self, role_profile, readiness_score, strengths, recommended_next):
        system_prompt = (
            "You are a career strategist. Write a concise, motivational assessment paragraph "
            "for a learner aiming at a dream job. Keep it practical and concrete."
        )
        user_prompt = (
            f"Target role: {role_profile['title']}\n"
            f"Readiness score: {readiness_score}\n"
            f"Current strengths: {', '.join(strengths) or 'early-stage profile'}\n"
            f"Recommended next skills: {', '.join(recommended_next) or 'portfolio depth'}"
        )
        ai_summary = self.ai_provider.generate(system_prompt, user_prompt, max_output_tokens=220)
        if ai_summary:
            return ai_summary

        strength_text = ", ".join(strengths[:4]) if strengths else "motivation and a developing foundation"
        next_text = ", ".join(recommended_next[:3]) if recommended_next else "portfolio quality and interview practice"
        return (
            f"Your profile is currently {readiness_score}% aligned with the {role_profile['title']} path. "
            f"You already bring {strength_text}, and the best momentum will come from closing gaps in {next_text}. "
            "A structured roadmap with project work, resume refinement, and interview practice should move you toward job-ready confidence."
        )

def _coerce_float(value, default=0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default
