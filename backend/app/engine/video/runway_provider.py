import os

from app.engine.video.base import VideoProvider


class RunwayProvider(VideoProvider):

    def __init__(self):
        self.api_key = os.getenv("RUNWAY_API_KEY")


    async def generate_video(
        self,
        image_url: str,
        prompt: str,
        metadata=None
    ) -> str:

        """
        Send image to Runway
        Generate cinematic ambient video
        Return video URL
        """

        # TODO:
        # Call Runway API here

        raise NotImplementedError