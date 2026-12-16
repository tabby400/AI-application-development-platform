from abc import ABC, abstractmethod
from typing import Dict, Any


class VideoProvider(ABC):

    @abstractmethod
    async def generate_video(
        self,
        image_url: str,
        prompt: str,
        metadata: Dict[str, Any] | None = None
    ) -> str:
        """
        Generate a video from an image.

        Returns:
            URL or location of generated video
        """
        pass