# app/engine/deployment/models.py

from typing import TypedDict


class DeploymentResult(TypedDict):
    url: str
    deployment_id: str
    status: str