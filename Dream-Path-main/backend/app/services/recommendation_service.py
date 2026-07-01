from __future__ import annotations

from app.services.catalog_service import list_certifications, list_learning_resources, list_mentorship_tracks
from app.services.nlp_service import tfidf_rank_texts


class RecommendationService:
    def recommend(self, analysis: dict):
        role = analysis["role"]
        missing_skills = [item["skill"] for item in analysis["skill_gap"]["missing_skills"]]
        focus_areas = analysis["focus_areas"]

        return {
            "learning_resources": self._rank_learning_resources(role["title"], missing_skills, focus_areas),
            "certifications": self._rank_certifications(role["title"], missing_skills),
            "project_blueprints": self._build_projects(role, missing_skills),
            "mentorship_tracks": list_mentorship_tracks(),
        }

    def _rank_learning_resources(self, role_title, missing_skills, focus_areas):
        resources = list_learning_resources()
        if not resources:
            return []

        query = " ".join([role_title] + missing_skills + focus_areas)
        search_texts = []
        for resource in resources:
            search_text = " ".join(
                [
                    resource.get("title", ""),
                    resource.get("description", ""),
                    " ".join(resource.get("skills", [])),
                    resource.get("level", ""),
                    resource.get("provider", ""),
                ]
            )
            search_texts.append(search_text)

        # Use scikit-learn TF-IDF ranking via nlp_service
        scores = tfidf_rank_texts(search_texts, query)
        ranked = sorted(
            (
                {
                    **resource,
                    "score": score,
                }
                for resource, score in zip(resources, scores)
            ),
            key=lambda item: (-item["score"], item.get("duration_weeks", float("inf"))),
        )
        return ranked[:6]

    def _rank_certifications(self, role_title, missing_skills):
        certifications = list_certifications()
        query = " ".join([role_title] + missing_skills)
        scored = []
        for certificate in certifications:
            text = " ".join(
                [
                    certificate["title"],
                    " ".join(certificate.get("skills", [])),
                    " ".join(certificate.get("target_roles", [])),
                ]
            ).lower()
            match_score = sum(1 for token in query.lower().split() if token in text)
            scored.append((match_score, certificate))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [certificate for _score, certificate in scored[:3]]

    def _build_projects(self, role, missing_skills):
        projects = []
        for index, project_name in enumerate(role["sample_projects"][:3]):
            suggested_skills = missing_skills[index : index + 3] or role["required_skills"][index : index + 3]
            projects.append(
                {
                    "title": project_name,
                    "goal": f"Use this project to demonstrate job-ready competence for {role['title']}.",
                    "skills_to_show": suggested_skills,
                    "deliverables": [
                        "GitHub repository with clean README",
                        "Short case study explaining decisions and outcomes",
                        "Deployable demo or API documentation",
                    ],
                }
            )
        return projects
