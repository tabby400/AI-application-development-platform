from abc import ABC, abstractmethod
from typing import Dict, Any


class ImageProvider(ABC):
    """
    Base abstraction for image generation providers.

    Veyron V1:
    - DALL-E 3 is the image generation provider.
    - Future image providers can implement this interface.
    """

    @abstractmethod
    def generate_image(
        self,
        prompt: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate an image from a text prompt.

        Returns:
            Dictionary containing generated image information.
        """
        pass