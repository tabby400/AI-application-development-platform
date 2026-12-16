import os

from app.engine.video.base import VideoProvider


class KlingProvider(VideoProvider):

    def __init__(self):
        self.api_key = os.getenv("KLING_API_KEY")


    async def generate_video(
        self,
        image_url: str,
        prompt: str,
        metadata=None
    ) -> str:

        # TODO:
        # Kling API implementation

        raise NotImplementedError