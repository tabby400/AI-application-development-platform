import subprocess
import socket
from typing import Dict, Any

from app.engine.deployment.base import DeploymentProvider


class DockerLocalProvider(DeploymentProvider):

    def __init__(self):
        self.running: Dict[str, str] = {}

    def _get_free_port(self) -> int:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("", 0))
            return s.getsockname()[1]

    async def deploy(
        self,
        build_id: str,
        build_path: str,
        env: Dict[str, str],
    ) -> Dict[str, Any]:

        container_name = f"veyron-{build_id}"

        container_port = int(env.get("PORT", 8000))
        host_port = self._get_free_port()

        print(f"[DOCKER] Building {container_name}")
        print(f"[DOCKER] Context: {build_path}")

        # ---------------------------------
        # Build image
        # ---------------------------------
        subprocess.run(
            [
                "docker",
                "build",
                "-t",
                container_name,
                ".",
            ],
            cwd=build_path,
            check=True,
        )

        # ---------------------------------
        # Remove existing container
        # ---------------------------------
        subprocess.run(
            [
                "docker",
                "rm",
                "-f",
                container_name,
            ],
            check=False,
        )

        print(f"[DOCKER] Starting container...")

        # ---------------------------------
        # Run container
        # ---------------------------------
        subprocess.run(
            [
                "docker",
                "run",
                "-d",
                "--name",
                container_name,
                "-p",
                f"{host_port}:{container_port}",
                "-e",
                f"PORT={container_port}",
                container_name,
            ],
            check=True,
        )

        # Local preview URL
        url = f"http://localhost:{host_port}"

        self.running[build_id] = container_name

        print(f"[DOCKER] Deployment complete")
        print(f"[DOCKER] Preview URL: {url}")

        return {
            "deployment_id": container_name,
            "deployment_url": url,
            "url": url,
            "subdomain": "localhost",
            "status": "complete",
            "provider": "docker",
            "host_port": host_port,
            "container_port": container_port,
        }

    async def destroy(self, deployment_id: str):

        subprocess.run(
            ["docker", "stop", deployment_id],
            check=False,
        )

        subprocess.run(
            ["docker", "rm", deployment_id],
            check=False,
        )

        return {
            "status": "destroyed",
            "deployment_id": deployment_id,
        }

    async def logs(self, deployment_id: str):

        logs = subprocess.check_output(
            ["docker", "logs", deployment_id]
        ).decode()

        return {
            "deployment_id": deployment_id,
            "logs": logs,
        }