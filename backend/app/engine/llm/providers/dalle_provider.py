import os
from typing import Dict, Any

from openai import OpenAI

from app.engine.llm.image_base import ImageProvider


class DalleProvider(ImageProvider):
    """
    OpenAI DALL-E 3 image generation provider.

    Veyron V1:
    - Only responsible for generating images.
    - Separate from text LLM providers (GPT, Claude, Gemini).
    """

    def __init__(self):

        self.api_key = os.getenv(
            "DALLE_API_KEY"
        )

        if not self.api_key:
            raise ValueError(
                "DALLE_API_KEY is missing"
            )

        self.model = os.getenv(
            "DALLE_MODEL",
            "dall-e-3"
        )

        self.client = OpenAI(
            api_key=self.api_key
        )


    def generate_image(
        self,
        prompt: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate an image using DALL-E 3.

        Returns:
            Generated image URL and metadata.
        """

        response = self.client.images.generate(
            model=self.model,

            prompt=prompt,

            size=kwargs.get(
                "size",
                "1792x1024"
            ),

            quality=kwargs.get(
                "quality",
                "standard"
            ),

            n=1,
        )


        image = response.data[0]


        return {
            "url": image.url,

            "revised_prompt": getattr(
                image,
                "revised_prompt",
                None
            ),

            "model": self.model
        }