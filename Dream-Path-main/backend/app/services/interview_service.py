from __future__ import annotations

import json

from app.services.ai_provider import AITextProvider


class InterviewQuestionService:
    def __init__(self):
        self.ai_provider = AITextProvider()

    def generate(self, payload: dict, analysis: dict):
        role = analysis["role"]
        missing_skills = [item["skill"] for item in analysis["skill_gap"]["missing_skills"]]
        experience_level = payload.get("experience_level", "")
        technologies = payload.get("technologies", [])

        # If technologies provided as string, split them
        if isinstance(technologies, str):
            technologies = [t.strip() for t in technologies.split(",") if t.strip()]

        highlighted_topics = (missing_skills[:3] + role["interview_topics"][:5])[:6]

        # Merge user-specified technologies into topics
        if technologies:
            highlighted_topics = list(dict.fromkeys(technologies[:3] + highlighted_topics))[:6]

        # Try AI-powered generation first
        ai_questions = self._generate_ai_questions(
            role["title"], experience_level, highlighted_topics
        )
        if ai_questions:
            return {
                "categories": ai_questions,
                "prep_plan": self._build_prep_plan(role["title"], highlighted_topics),
            }

        # Fallback: template-based questions
        exp_qualifier = f" for a {experience_level} candidate" if experience_level else ""
        categories = [
            {
                "category": "Role Fundamentals",
                "questions": [
                    {
                        "question": f"What core responsibilities do you expect in a {role['title']} role{exp_qualifier}, and how would you prioritize them in your first 90 days?",
                        "hint": "Focus on understanding the team's current priorities and how your skills map to immediate impact areas.",
                    },
                    {
                        "question": f"Which of your projects best demonstrates readiness for a {role['title']} position, and what tradeoffs did you make?",
                        "hint": "Choose a project with clear constraints. Explain what you optimised for and what you sacrificed.",
                    },
                    {
                        "question": f"How do you decide whether a solution is good enough to ship for a {role['title']} workflow?",
                        "hint": "Discuss the balance between quality, speed, and user impact. Mention testing and iteration.",
                    },
                ],
            },
            {
                "category": "Technical Depth",
                "questions": [
                    {
                        "question": f"Explain how you would approach {topic} in a production-oriented project.",
                        "hint": f"Walk through architecture decisions, tooling choices, and how you'd validate your {topic} implementation.",
                    }
                    for topic in highlighted_topics[:3]
                ],
            },
            {
                "category": "System Design",
                "questions": [
                    {
                        "question": f"Design a high-level architecture for a system that uses {highlighted_topics[0] if highlighted_topics else role['title']} at scale. Walk through your key components.",
                        "hint": "Start with requirements, then draw out major components, data flow, and scaling considerations.",
                    },
                    {
                        "question": "How would you handle a scenario where your system needs to process 10x more traffic than currently expected?",
                        "hint": "Discuss horizontal scaling, caching, load balancing, and database optimization strategies.",
                    },
                    {
                        "question": "Describe how you would design an API for a feature that multiple teams depend on. What would you prioritize?",
                        "hint": "Cover versioning, backward compatibility, documentation, error handling, and rate limiting.",
                    },
                ],
            },
            {
                "category": "Projects and Problem Solving",
                "questions": [
                    {
                        "question": "Describe a time you had to debug an issue you did not understand at first. What did you do next?",
                        "hint": "Show your systematic debugging process: reproduce, isolate, hypothesize, test, fix.",
                    },
                    {
                        "question": "If a recruiter asked you to improve one of your existing projects before applying, what would you change and why?",
                        "hint": "Pick a real project and identify a concrete improvement that shows growth mindset.",
                    },
                    {
                        "question": "How would you validate that your solution is actually solving the user's problem?",
                        "hint": "Mention user research, metrics, A/B testing, and feedback loops.",
                    },
                ],
            },
            {
                "category": "Behavioral and Growth",
                "questions": [
                    {
                        "question": "Tell me about a time you learned a new tool or concept under a deadline.",
                        "hint": "Use the STAR method: Situation, Task, Action, Result. Show adaptability.",
                    },
                    {
                        "question": "How do you stay organized when balancing learning, projects, and applications?",
                        "hint": "Mention specific tools, routines, or frameworks you use for time management.",
                    },
                    {
                        "question": "Describe feedback you received on a project and how you responded to it.",
                        "hint": "Show that you received the feedback constructively and made concrete improvements.",
                    },
                ],
            },
        ]

        return {"categories": categories, "prep_plan": self._build_prep_plan(role["title"], highlighted_topics)}

    def _generate_ai_questions(self, role_title, experience_level, topics):
        """Generate interview questions using AI with categorization."""
        exp_context = f" for a {experience_level} level candidate" if experience_level else ""
        topics_str = ", ".join(topics) if topics else "general role competencies"

        system_prompt = (
            "You are a senior technical interviewer. Generate interview questions "
            "categorized into exactly 5 categories: 'Role Fundamentals', 'Technical Depth', "
            "'System Design', 'Projects and Problem Solving', 'Behavioral and Growth'. "
            "Each category should have exactly 3 questions. "
            "Each question must have a 'question' field and a 'hint' field (a brief tip for answering). "
            "STRICTLY output raw valid JSON ONLY. Do NOT use markdown code fences (```json or ```). "
            "Do NOT include any explanations, greetings, or additional text before or after the JSON. "
            "Return ONLY an array of objects with 'category' and 'questions' keys."
        )
        user_prompt = (
            f"Target role: {role_title}{exp_context}\n"
            f"Key technologies/topics to cover: {topics_str}\n"
            "Generate realistic, challenging interview questions."
        )

        ai_result = self.ai_provider.generate(system_prompt, user_prompt, max_output_tokens=1200)
        if not ai_result:
            return None

        try:
            # Strip potential markdown fences
            cleaned = ai_result.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned[3:]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]
                cleaned = cleaned.strip()

            parsed = json.loads(cleaned)
            if isinstance(parsed, list) and len(parsed) >= 3:
                # Validate structure
                for category in parsed:
                    if not isinstance(category.get("questions"), list):
                        return None
                    for q in category["questions"]:
                        if isinstance(q, str):
                            # Convert plain string questions to objects with hints
                            idx = category["questions"].index(q)
                            category["questions"][idx] = {"question": q, "hint": "Think through your answer systematically."}
                        elif isinstance(q, dict) and "question" not in q:
                            return None
                return parsed
        except (json.JSONDecodeError, TypeError, KeyError):
            pass

        return None

    def _build_prep_plan(self, role_title, topics):
        system_prompt = "Create a short interview preparation plan with 4 practical steps."
        user_prompt = f"Target role: {role_title}\nTopics to focus on: {', '.join(topics)}"
        ai_plan = self.ai_provider.generate(system_prompt, user_prompt, max_output_tokens=180)
        if ai_plan:
            return [line.strip("- ").strip() for line in ai_plan.splitlines() if line.strip()]

        return [
            f"Review fundamentals for {', '.join(topics[:3])} and prepare one explanation for each.",
            "Practice two project walkthroughs with metrics, decisions, and lessons learned.",
            "Run at least three mock interviews covering both technical and behavioral prompts.",
            "Prepare concise answers for strengths, weaknesses, and why this target role fits your goals.",
        ]
