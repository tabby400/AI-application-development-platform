from typing import Dict, Any

from app.engine.video.factory import get_video_provider


class VideoAgent:
    """
    Video generation agent for Veyron Media AI Pipeline.

    Responsibilities:
    - Read the asset manifest.
    - Identify image assets that should be animated.
    - Generate video clips using the configured video provider.
    - Return updated asset metadata.

    Not responsible for:
    - workflow orchestration
    - progress events
    - Temporal activities
    - user-uploaded video processing
    - 3D composition
    - deployment
    """

    def __init__(self):
        self.provider = get_video_provider()


    # =====================================================
    # FIND ASSETS THAT SHOULD BE ANIMATED
    # =====================================================

    def get_animated_assets(
        self,
        asset_manifest: Dict[str, Any]
    ) -> list[Dict[str, Any]]:

        assets = asset_manifest.get(
            "assets",
            []
        )

        animated_assets = []

        for asset in assets:

            # Only images can go through
            # the Video Agent animation step.
            if asset.get("type") != "image":
                continue

            # Only animate assets explicitly
            # marked as animate=True.
            if not asset.get(
                "animate",
                False
            ):
                continue

            animated_assets.append(
                asset
            )

        return animated_assets


    # =====================================================
    # SINGLE VIDEO GENERATION
    # =====================================================

    def generate_video(
        self,
        asset: Dict[str, Any],
        scene_mood: str = ""
    ) -> Dict[str, Any]:

        asset_id = asset.get(
            "id"
        )

        image_url = asset.get(
            "b2_url"
        )

        if not image_url:
            raise ValueError(
                f"Missing image URL for asset: {asset_id}"
            )


        animation_prompt = (
            "Cinematic ambient motion, "
            "subtle parallax, "
            "slow movement"
        )


        if scene_mood:
            animation_prompt = (
                f"{animation_prompt}, "
                f"{scene_mood}"
            )


        video_url = self.provider.generate_video(
            image_url=image_url,
            prompt=animation_prompt
        )


        return {
            **asset,

            "video_url": video_url,

            "animation_prompt": animation_prompt,

            "video_status": "generated"
        }