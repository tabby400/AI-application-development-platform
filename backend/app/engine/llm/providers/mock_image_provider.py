from typing import Dict, Any


class MockImageProvider:

    def generate_image(
        self,
        prompt: str,
        **kwargs
    ) -> Dict[str, Any]:

        return {
            "url": f"mock://image/{prompt[:20]}.png",
            "model": "mock-image"
        }