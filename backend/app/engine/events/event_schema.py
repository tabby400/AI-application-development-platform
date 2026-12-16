from pydantic import BaseModel, Field
from typing import Literal, Optional
from datetime import datetime


class BuildEvent(BaseModel):

    event_type: Literal[
        "agent_started",
        "agent_progress",
        "agent_complete",
        "agent_error",
        "build_complete"
    ]

    build_id: str

    # Added "image" because of the new media pipeline
    agent: Literal[
        "architect",
        "image",
        "video",
        "composer",
        "ui",
        "backend",
        "database",
        "security",
        "devops",
        "testing",
        "assembler"
    ]

    status: Literal[
        "waiting",
        "active",
        "complete",
        "error"
    ]

    progress: int = Field(
        ge=0,
        le=100
    )

    message: str

    timestamp: datetime = Field(
        default_factory=datetime.utcnow
    )

    deployment_url: Optional[str] = None