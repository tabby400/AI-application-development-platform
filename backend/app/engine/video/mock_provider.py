from app.engine.video.base import VideoProvider


class MockVideoProvider(VideoProvider):

    async def generate_video(
        self,
        image_url: str,
        prompt: str,
        metadata=None
    ) -> str:

        return "https://mock-veyron-video.local/generated_clip.mp4"