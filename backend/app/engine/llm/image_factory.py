import os

from .providers.dalle_provider import DalleProvider
from .providers.mock_image_provider import MockImageProvider


def get_image_provider():
    """
    Returns the configured image generation provider.

    Veyron V1:
    - DALL-E 3 is the production image provider.
    - Mock provider is used during development without API keys.
    - Kept separate from text LLM providers.
    """

    provider = os.getenv(
        "IMAGE_PROVIDER",
        "mock"
    ).lower()


    if provider == "mock":
        return MockImageProvider()


    if provider == "dalle":
        return DalleProvider()


    raise ValueError(
        f"Unsupported image provider: {provider}"
    )