
import os

from app.engine.deployment.providers.docker_local import DockerLocalProvider
from app.engine.deployment.providers.railway import RailwayProvider
from app.engine.deployment.providers.mock_provider import MockDeploymentProvider


def get_deployment_provider():

    provider = os.getenv("DEPLOYMENT_PROVIDER", "docker").lower().strip()

    if provider == "mock":
        return MockDeploymentProvider()

    if provider == "railway":
        return RailwayProvider()

    if provider == "docker":
        return DockerLocalProvider()

    raise ValueError(f"Unsupported deployment provider: {provider}")
