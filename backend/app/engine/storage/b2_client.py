import os
import json
import tempfile
from datetime import datetime, timedelta
from typing import Optional

from b2sdk.v2 import InMemoryAccountInfo, B2Api


class B2Client:
    """
    Backblaze B2 storage client for Veyron artifacts.

    Features:
    - Automatic mock mode if env vars are missing
    - Automatic mock mode if connection fails
    - Upload local files
    - Upload JSON artifacts
    - List expired user uploads
    - Delete expired user uploads
    """

    def __init__(self):
        self.key_id = os.getenv("BACKBLAZE_KEY_ID")
        self.app_key = os.getenv("BACKBLAZE_APP_KEY")
        self.bucket_name = os.getenv("BACKBLAZE_BUCKET_NAME")

        self.enabled = False
        self.b2 = None
        self.bucket = None

        # =====================================================
        # MOCK MODE (Missing configuration)
        # =====================================================
        if not all([self.key_id, self.app_key, self.bucket_name]):
            print("[B2 WARNING] Missing Backblaze configuration → running in MOCK MODE")
            return

        # =====================================================
        # CONNECT TO BACKBLAZE
        # =====================================================
        try:
            info = InMemoryAccountInfo()

            self.b2 = B2Api(info)

            self.b2.authorize_account(
                "production",
                self.key_id,
                self.app_key,
            )

            self.bucket = self.b2.get_bucket_by_name(self.bucket_name)

            self.enabled = True

            print(f"[B2] Connected successfully to bucket '{self.bucket_name}'")

        except Exception as e:
            print(f"[B2 ERROR] {e}")
            print("[B2] Falling back to MOCK MODE")

            self.enabled = False
            self.b2 = None
            self.bucket = None

    # =====================================================
    # FILE UPLOAD
    # =====================================================
    def upload_file(
        self,
        file_path: str,
        object_name: Optional[str] = None,
    ) -> str:

        if not self.enabled:
            print(f"[B2 MOCK] Upload skipped: {file_path}")
            return f"mock://b2/{file_path}"

        if object_name is None:
            object_name = (
                f"veyron/"
                f"{datetime.utcnow().isoformat()}_"
                f"{os.path.basename(file_path)}"
            )

        self.bucket.upload_local_file(
            local_file=file_path,
            file_name=object_name,
        )

        url = self.bucket.get_download_url(object_name)

        print(f"[B2] Uploaded -> {object_name}")

        return url

    # =====================================================
    # JSON UPLOAD
    # =====================================================
    def upload_json(
        self,
        build_id: str,
        agent: str,
        data: dict,
    ) -> str:

        if not self.enabled:
            print(f"[B2 MOCK] Upload skipped: {build_id}/{agent}.json")
            return f"mock://b2/{build_id}/{agent}.json"

        object_name = f"veyron/{build_id}/{agent}.json"

        with tempfile.NamedTemporaryFile(
            mode="w",
            delete=False,
            suffix=".json",
            encoding="utf-8",
        ) as tmp:
            json.dump(data, tmp, indent=2)
            temp_path = tmp.name

        try:
            self.bucket.upload_local_file(
                local_file=temp_path,
                file_name=object_name,
            )

            url = self.bucket.get_download_url(object_name)

            print(f"[B2] Uploaded JSON -> {object_name}")

            return url

        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    # =====================================================
    # LIST EXPIRED USER UPLOADS
    # =====================================================
    def list_user_uploads(
        self,
        older_than_days: int,
    ) -> list:
        """
        Find user-uploaded media older than the configured
        retention period.

        Only files under:

        builds/{build_id}/uploads/

        are considered for cleanup.
        """

        if not self.enabled:
            print("[B2 MOCK] Cleanup skipped: B2 is not enabled")
            return []

        cutoff = datetime.utcnow() - timedelta(
            days=older_than_days
        )

        old_uploads = []

        for file_version, _ in self.bucket.ls(
            folder_to_list="builds/",
            recursive=True,
        ):
            file_name = file_version.file_name

            # Only user uploads are eligible for cleanup.
            if not file_name.startswith("builds/"):
                continue

            if "/uploads/" not in file_name:
                continue

            upload_time = datetime.fromtimestamp(
                file_version.upload_timestamp / 1000
            )

            if upload_time < cutoff:
                old_uploads.append(
                    {
                        "file_name": file_name,
                        "file_id": file_version.id_,
                        "upload_timestamp": file_version.upload_timestamp,
                    }
                )

        return old_uploads

    # =====================================================
    # DELETE FILE VERSION
    # =====================================================
    def delete_file(
        self,
        file_id: str,
        file_name: str,
    ) -> bool:
        """
        Delete a user-uploaded file version from Backblaze B2.
        """

        if not self.enabled:
            print(
                f"[B2 MOCK] Delete skipped: {file_name}"
            )
            return False

        self.bucket.delete_file_version(
            file_id=file_id,
            file_name=file_name,
        )

        print(f"[B2] Deleted -> {file_name}")

        return True