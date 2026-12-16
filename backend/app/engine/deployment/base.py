# app/engine/deployment/base.py

from abc import ABC, abstractmethod
from typing import Dict, Any


class DeploymentResult(Dict[str, Any]):
    url: str
    deployment_id: str
    status: str


class DeploymentProvider(ABC):

    @abstractmethod
    async def deploy(
        self,
        build_id: str,
        build_path: str,
        env: Dict[str, str]
    ) -> DeploymentResult:
        pass

    @abstractmethod
    async def destroy(self, deployment_id: str):
        pass

    @abstractmethod
    async def logs(self, deployment_id: str):
        pass