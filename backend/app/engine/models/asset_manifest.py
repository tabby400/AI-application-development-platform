from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class AssetItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    filename: str
    b2_url: str
    type: str
    size: int
    dimensions: Optional[str] = None
    animate: bool = False
    video_url: Optional[str] = None
    video_status: Optional[str] = None


class AssetManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    assets: List[AssetItem] = []