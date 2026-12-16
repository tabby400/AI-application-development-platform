import os
import base64
import tempfile
from typing import Dict, Any

import requests

from app.engine.llm.image_factory import get_image_provider
from app.engine.storage.b2_client import B2Client


class ImageAgent:
    """
    Image generation agent for Veyron Media AI Pipeline.

    Responsibilities:
    - Read media_plan from BuildSpec.
    - Generate images using configured provider.
    - Download generated images.
    - Store generated images in Backblaze B2.
    - Return generated image metadata.

    Not responsible for:
    - workflow orchestration
    - progress events
    - Temporal activities
    - video generation
    - animation
    - 3D composition
    - user uploads
    """

    def __init__(self):
        self.provider = get_image_provider()
        self.b2 = B2Client()

    # =====================================================
    # BATCH IMAGE GENERATION
    # Called by Temporal activity
    # =====================================================

    def generate_images(
        self,
        build_spec: Dict[str, Any]
    ) -> Dict[str, Any]:

        media_plan = build_spec.get(
            "media_plan",
            {}
        )

        images = media_plan.get(
            "generate_images",
            []
        )

        generated_assets = []

        for image_request in images:

            asset = self.generate_image(
                build_id=build_spec.get("build_id"),
                image_request=image_request
            )

            generated_assets.append(
                asset
            )

        return {
            "build_id": build_spec.get(
                "build_id"
            ),
            "generated_images": generated_assets
        }

    # =====================================================
    # SINGLE IMAGE GENERATION
    # =====================================================

    def generate_image(
        self,
        build_id: str,
        image_request: Dict[str, Any]
    ) -> Dict[str, Any]:

        image_id = image_request.get(
            "id"
        )

        prompt = image_request.get(
            "prompt"
        )

        if not prompt:
            raise ValueError(
                "Image prompt missing"
            )

        result = self.provider.generate_image(
            prompt=prompt
        )

        image_url = result["url"]

        b2_url = self.store_image(
            build_id=build_id,
            image_id=image_id,
            image_url=image_url
        )

        return {
            "id": image_id,
            "prompt": prompt,
            "placement": image_request.get(
                "placement"
            ),
            "orientation": image_request.get(
                "orientation"
            ),
            "animate": image_request.get(
                "animate",
                False
            ),
            "status": "generated",
            "b2_url": b2_url,
            "model": result["model"]
        }

    # =====================================================
    # DOWNLOAD IMAGE + STORE IN B2
    # =====================================================

    def store_image(
        self,
        build_id: str,
        image_id: str,
        image_url: str
    ) -> str:

        temp_path = None

        try:
            # MOCK MODE: fake provider URL
            if image_url.startswith("mock://"):
                # Tiny 1x1 transparent PNG
                png_bytes = base64.b64decode(
                    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO5X4YkAAAAASUVORK5CYII="
                )

                with tempfile.NamedTemporaryFile(
                    suffix=".png",
                    delete=False
                ) as temp_file:
                    temp_file.write(png_bytes)
                    temp_path = temp_file.name

            else:
                response = requests.get(
                    image_url,
                    timeout=30
                )
                response.raise_for_status()

                with tempfile.NamedTemporaryFile(
                    suffix=".png",
                    delete=False
                ) as temp_file:
                    temp_file.write(response.content)
                    temp_path = temp_file.name

            object_name = (
                f"builds/"
                f"{build_id}/"
                f"generated/"
                f"images/"
                f"{image_id}.png"
            )

            return self.b2.upload_file(
                file_path=temp_path,
                object_name=object_name
            )

        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(
                    temp_path
                )