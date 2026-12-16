import os
from typing import Dict, Any

from anthropic import Anthropic

from app.engine.llm.base import LLMProvider


class ClaudeProvider(LLMProvider):
    """
    Anthropic Claude provider.
    """

    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY")

        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY is missing")

        # Read the global model configured in .env
        self.model = os.getenv(
            "LLM_MODEL",
            "claude-sonnet-4"
        )

        self.client = Anthropic(
            api_key=self.api_key
        )

    def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:

        response = self.client.messages.create(
            model=self.model,
            max_tokens=8192,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return {
            "text": response.content[0].text,
            "raw": response,
        }