from typing import Dict, List, Optional

from app.engine.models.asset_manifest import AssetManifest, AssetItem


class AssetManifestService:
    """
    Creates and manages asset manifests for Veyron builds.

    The asset manifest is the contract between:

    - uploaded assets
    - Architect Agent
    - Image Agent
    - Video Agent
    - Claude 3D Composer

    Storage format:

    build_id -> list of assets
    """

    def __init__(self):
        # Temporary V1 storage.
        # Later  i will have tomove to Supabase/Postgres.
        self.manifests: Dict[str, List[AssetItem]] = {}

    def add_asset(
        self,
        build_id: str,
        asset_id: str,
        filename: str,
        b2_url: str,
        asset_type: str,
        size: int,
        dimensions: Optional[str] = None,
        animate: bool = False,
        video_url: Optional[str] = None,
        video_status: Optional[str] = None,
    ):
        """
        Add an asset to a specific build manifest.
        """

        if build_id not in self.manifests:
            self.manifests[build_id] = []

        asset = AssetItem(
            id=asset_id,
            filename=filename,
            b2_url=b2_url,
            type=asset_type,
            size=size,
            dimensions=dimensions,
            animate=animate,
            video_url=video_url,
            video_status=video_status,
        )

        self.manifests[build_id].append(asset)

    def generate_manifest(self, build_id: str) -> AssetManifest:
        """
        Generate the asset manifest for a build.
        """

        assets = self.manifests.get(build_id, [])

        return AssetManifest(assets=assets)

    def get_manifest(self, build_id: str) -> AssetManifest:
        """
        Retrieve existing manifest.
        """

        return self.generate_manifest(build_id)