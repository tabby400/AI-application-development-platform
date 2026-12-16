from typing import List, Literal, Optional, Dict, Any

from pydantic import BaseModel, ConfigDict, Field

from app.engine.models.stack_config import StackConfig


class GeneratedImagePlan(BaseModel):
    """
    Images that Veyron must generate using DALL-E 3.
    """

    model_config = ConfigDict(extra="forbid")

    id: str
    prompt: str
    placement: str
    orientation: Literal[
        "landscape",
        "portrait"
    ]
    animate: bool


class UserUploadAsset(BaseModel):
    """
    User uploaded images/videos stored in B2.
    """

    model_config = ConfigDict(extra="forbid")

    id: str
    b2_url: str
    type: Literal[
        "image",
        "video"
    ]
    placement: str
    animate: bool


class MediaPlan(BaseModel):
    """
    Contract between Architect,
    Image Agent,
    Video Agent,
    Claude Composer.
    """

    model_config = ConfigDict(extra="forbid")

    generate_images: List[GeneratedImagePlan] = Field(
        default_factory=list
    )

    user_uploads: List[UserUploadAsset] = Field(
        default_factory=list
    )

    animation_style: str

    scene_mood: str


class BuildSpec(BaseModel):

    model_config = ConfigDict(extra="forbid")

    build_id: str

    project_id: str

    prompt: str

    stack: StackConfig

    features: List[str]

    complexity: Literal[
        "low",
        "medium",
        "high"
    ]

    agents: List[str]

    created_at: str

    # ==========================================
    # MEDIA PIPELINE INPUT
    # ==========================================

    media_plan: Optional[MediaPlan] = None

    # ==========================================
    # MEDIA PIPELINE OUTPUTS
    # ==========================================

    generated_images: Optional[Dict[str, Any]] = None

    generated_videos: Optional[Dict[str, Any]] = None

    composer_output: Optional[Dict[str, Any]] = None

    # ==========================================
    # ASSET MANIFEST
    # ==========================================

    asset_manifest: Optional[Dict[str, Any]] = None