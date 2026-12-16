from typing import Dict, Any
from app.engine.llm.base import LLMProvider


class GPTProvider(LLMProvider):
    """
    OpenAI provider (stub for V1)
    """

    def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        return {
            "text": f"[GPT STUB RESPONSE]: {prompt}",
            "raw": {
                "provider": "openai",
                "status": "stub"
            }
        }