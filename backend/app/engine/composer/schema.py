from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict


class Vector3(BaseModel):
    model_config = ConfigDict(extra="forbid")

    x: float
    y: float
    z: float



class CameraConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    position: Vector3
    target: Vector3
    scroll_enabled: bool



class AssetPlacement(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str

    type: Literal[
        "image",
        "video"
    ]

    url: str


    # THREE.JS REQUIREMENTS
    # Images -> PlaneGeometry + TextureLoader
    # Videos -> PlaneGeometry + VideoTexture

    geometry: Literal[
        "plane"
    ] = "plane"


    texture_type: Literal[
        "texture",
        "video_texture"
    ]


    position: Vector3

    rotation: Vector3

    scale: Vector3


    # VIDEO BEHAVIOUR

    autoplay: Optional[bool] = False

    loop: Optional[bool] = False

    muted: Optional[bool] = True



class LightingConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ambient_light: bool

    directional_light: bool



class AnimationConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    asset_id: str

    trigger: Literal[
        "load",
        "scroll",
        "hover"
    ]

    effect: str



class WebGLFallback(BaseModel):
    model_config = ConfigDict(extra="forbid")

    enabled: bool

    static_images: List[str]



class ThreeSceneSchema(BaseModel):
    """
    Claude's required Three.js scene output.

    Validates:
    - camera
    - asset placement
    - lighting
    - animations
    - WebGL fallback
    """

    model_config = ConfigDict(extra="forbid")

    camera: CameraConfig

    assets: List[AssetPlacement]

    lighting: LightingConfig

    animations: List[AnimationConfig]

    fallback: WebGLFallback