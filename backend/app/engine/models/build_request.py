from typing import List, Dict, Any

from pydantic import BaseModel, Field


class BuildRequest(BaseModel):

    prompt: str = Field(
        ...,
        description="Describe what you want to build.",
        example="Build a luxury restaurant website"
    )

    assets: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Uploaded media assets from B2"
    )