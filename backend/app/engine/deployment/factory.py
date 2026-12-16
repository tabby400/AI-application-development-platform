# app/engine/deployment/factory.py

import os

from app.engine.deployment.providers.docker_local import DockerLocalProvider
from app.engine.deployment.providers.railway import RailwayProvider


def get_deployment_provider():

    provider = os.getenv("DEPLOYMENT_PROVIDER", "docker")

    if provider == "railway":
        return RailwayProvider()

    return DockerLocalProvider()