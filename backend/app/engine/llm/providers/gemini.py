import os
from typing import Dict, Any

from google import genai

from app.engine.llm.base import LLMProvider


class GeminiProvider(LLMProvider):
    """
    Google Gemini provider.
    """

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")

        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is missing")

        self.model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

        self.client = genai.Client(api_key=self.api_key)

    def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
        )

        return {
            "text": response.text,
            "raw": response,
        }