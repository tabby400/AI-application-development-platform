import os

from app.engine.video.mock_provider import MockVideoProvider
from app.engine.video.runway_provider import RunwayProvider
from app.engine.video.kling_provider import KlingProvider


def get_video_provider():

    provider = os.getenv(
        "VIDEO_PROVIDER",
        "mock"
    ).lower()

    if provider == "runway":
        return RunwayProvider()

    if provider == "kling":
        return KlingProvider()

    return MockVideoProvider()