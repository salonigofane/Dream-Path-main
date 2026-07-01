from __future__ import annotations

from flask import current_app


class AITextProvider:
    def __init__(self):
        self.base_url = current_app.config.get("OLLAMA_BASE_URL", "http://localhost:11434/v1")
        self.model = current_app.config.get("OLLAMA_MODEL", "gemma4:e2b")
        self.client = None

        try:
            from openai import OpenAI
            # Ollama doesn't require an API key, but the OpenAI client requires one to be set
            self.client = OpenAI(base_url=self.base_url, api_key="ollama")
        except Exception as error:
            current_app.logger.warning("Ollama client unavailable: %s", error)

    def generate(self, system_prompt: str, user_prompt: str, max_output_tokens: int = 500):
        if not self.client:
            return None

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                max_tokens=max_output_tokens,
            )
            return response.choices[0].message.content.strip()
        except Exception as error:
            current_app.logger.warning("Ollama generation failed: %s", error)
            return None
