from __future__ import annotations

from app.services.ai_provider import AITextProvider
from app.services.nlp_service import (
    extract_keywords_spacy,
    fuzzy_ats_score,
)
from app.utils.text import normalize_list_input, unique_list


class ResumeOptimizerService:
    def __init__(self):
        self.ai_provider = AITextProvider()

    def optimize(self, payload: dict, analysis: dict):
        role = analysis["role"]
        job_description = payload.get("target_job_description", "")
        resume_text = payload.get("resume_text", "")
        highlights = normalize_list_input(payload.get("experience_highlights"))

        # Use spaCy for keyword extraction
        reference_text = job_description or " ".join(role["resume_keywords"] + role["required_skills"])
        job_keywords = extract_keywords_spacy(reference_text, limit=14)
        resume_keywords = extract_keywords_spacy(resume_text, limit=18)

        # Use fuzzywuzzy for ATS scoring
        ats_result = fuzzy_ats_score(resume_keywords, job_keywords, threshold=75)
        ats_score = ats_result["ats_score"]
        matched_keywords = ats_result["matched_keywords"]
        missing_keywords = ats_result["missing_keywords"]

        # AI-powered bullet rewriting
        revised_bullets = self._rewrite_bullets(highlights, missing_keywords, role["title"])
        professional_summary = self._build_summary(role["title"], matched_keywords, missing_keywords)

        return {
            "ats_score": ats_score,
            "matched_keywords": matched_keywords,
            "missing_keywords": missing_keywords[:10],
            "improvement_tips": [
                "Add measurable outcomes to each experience bullet.",
                "Mirror important job-description keywords naturally in summary, skills, and project sections.",
                "Group technical skills into clear categories so recruiters can scan faster.",
                "Highlight one flagship project that directly matches the target role.",
            ],
            "optimized_sections": {
                "professional_summary": professional_summary,
                "skills_section": unique_list(role["required_skills"][:8] + role["optional_skills"][:4]),
                "revised_bullets": revised_bullets,
            },
        }

    def _rewrite_bullets(self, highlights, missing_keywords, role_title):
        """Rewrite experience bullets using AI to naturally incorporate missing keywords."""
        if not highlights:
            highlights = [
                f"Built a portfolio-ready project aligned with {role_title} responsibilities.",
                "Improved code quality and delivery speed through structured iteration and testing.",
                "Collaborated on problem solving, documentation, and feature execution.",
            ]

        # Try AI-powered rewriting first
        missing_str = ", ".join(missing_keywords[:6]) if missing_keywords else "business impact, production readiness"
        bullets_text = "\n".join(f"- {h}" for h in highlights[:4])

        system_prompt = (
            "You are an expert resume writer and ATS optimization specialist. "
            "Rewrite the following experience bullet points to naturally incorporate "
            "the missing keywords while keeping the achievements authentic and measurable. "
            "STRICTLY output raw text only. Do NOT use markdown code fences. "
            "Do NOT include any explanations, greetings, or additional text. "
            "Return ONLY the rewritten bullets, one per line, prefixed with '- '."
        )
        user_prompt = (
            f"Target role: {role_title}\n"
            f"Missing keywords to incorporate: {missing_str}\n\n"
            f"Original bullets:\n{bullets_text}"
        )

        ai_result = self.ai_provider.generate(system_prompt, user_prompt, max_output_tokens=400)
        if ai_result:
            rewritten = [
                line.lstrip("- ").strip()
                for line in ai_result.strip().splitlines()
                if line.strip() and line.strip() != "-"
            ]
            if rewritten:
                return rewritten[:4]

        # Fallback: template-based rewriting
        rewritten = []
        for index, highlight in enumerate(highlights[:4]):
            keyword = missing_keywords[index] if index < len(missing_keywords) else "business impact"
            rewritten.append(
                f"{highlight.rstrip('.')} while emphasizing {keyword}, measurable outcomes, and production readiness."
            )
        return rewritten

    def _build_summary(self, role_title, matched_keywords, missing_keywords):
        system_prompt = "Write a concise ATS-friendly professional summary for a resume. Keep it to 2 sentences."
        user_prompt = (
            f"Target role: {role_title}\n"
            f"Already represented keywords: {', '.join(matched_keywords)}\n"
            f"Important missing keywords: {', '.join(missing_keywords[:6])}"
        )
        ai_summary = self.ai_provider.generate(system_prompt, user_prompt, max_output_tokens=160)
        if ai_summary:
            return ai_summary

        priority_terms = ", ".join((matched_keywords + missing_keywords)[:5]) or "modern web and data skills"
        return (
            f"Results-oriented candidate targeting {role_title} opportunities, with practical experience delivering projects and learning fast in cross-functional environments. "
            f"Comfortable with {priority_terms}, and focused on shipping measurable, user-centered outcomes."
        )
