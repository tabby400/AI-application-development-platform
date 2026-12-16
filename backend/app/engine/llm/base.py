from abc import ABC, abstractmethod
from typing import Dict, Any


class LLMProvider(ABC):

    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """
        All providers MUST return:
        {
            "text": str,
            "raw": dict
        }
        """
        pass