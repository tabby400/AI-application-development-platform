import os
from pathlib import Path

from app.engine.storage.b2_client import B2Client


class UploadService:
    """
    Handles user media uploads for the AI Media Pipeline.

    Responsibilities:
    - Validate uploaded files
    - Upload files to Backblaze B2
    - Return upload metadata
    """

    ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
    ALLOWED_VIDEO_EXTENSIONS = {"mp4", "mov", "webm"}

    MAX_IMAGE_SIZE_MB = int(
        os.getenv("MAX_USER_IMAGE_SIZE_MB", 10)
    )

    MAX_VIDEO_SIZE_MB = int(
        os.getenv("MAX_USER_VIDEO_SIZE_MB", 100)
    )

    def __init__(self):
        self.b2 = B2Client()

    def validate_file(
        self,
        file_name: str,
        file_size: int
    ) -> str:
        """
        Validate uploaded media according to the AI Media Pipeline brief.

        Returns:
            image | video
        """

        extension = Path(file_name).suffix.lower().replace(".", "")

        if extension in self.ALLOWED_IMAGE_EXTENSIONS:

            max_size = self.MAX_IMAGE_SIZE_MB * 1024 * 1024

            if file_size > max_size:
                raise ValueError(
                    f"Image exceeds maximum size of {self.MAX_IMAGE_SIZE_MB} MB."
                )

            return "image"

        if extension in self.ALLOWED_VIDEO_EXTENSIONS:

            max_size = self.MAX_VIDEO_SIZE_MB * 1024 * 1024

            if file_size > max_size:
                raise ValueError(
                    f"Video exceeds maximum size of {self.MAX_VIDEO_SIZE_MB} MB."
                )

            return "video"

        raise ValueError(
            "Unsupported file type. "
            "Allowed: JPG, JPEG, PNG, WebP, MP4, MOV, WebM."
        )

    def upload(
        self,
        build_id: str,
        file_path: str,
        file_name: str,
        file_size: int
    ) -> dict:
        """
        Validate and upload user media to Backblaze B2.

        Storage format:
        builds/{build_id}/uploads/{file_name}

        Returns metadata used later by the asset manifest.
        """

        media_type = self.validate_file(
            file_name=file_name,
            file_size=file_size
        )

        object_name = (
            f"builds/"
            f"{build_id}/"
            f"uploads/"
            f"{file_name}"
        )

        b2_url = self.b2.upload_file(
            file_path=file_path,
            object_name=object_name
        )

        return {
            "filename": file_name,
            "b2_url": b2_url,
            "type": media_type,
            "size": file_size,
            "object_name": object_name
        }