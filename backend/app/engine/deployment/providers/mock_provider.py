
from typing import Dict, Any
from app.engine.deployment.base import DeploymentProvider


class MockDeploymentProvider(DeploymentProvider):

    async def deploy(
        self,
        build_id: str,
        build_path: str,
        env: Dict[str, str],
    ) -> Dict[str, Any]:

        url = f"http://localhost:8000/preview/{build_id}"

        print(f"[MOCK DEPLOYMENT] Build: {build_id}")
        print(f"[MOCK DEPLOYMENT] Preview URL: {url}")

        return {
            "deployment_id": f"mock-{build_id}",
            "deployment_url": url,
            "url": url,
            "preview_url": url,
            "status": "success",
            "provider": "mock",
        }

    async def destroy(self, deployment_id: str):
        return {
            "status": "destroyed",
            "deployment_id": deployment_id,
        }

    async def logs(self, deployment_id: str):
        return {
            "deployment_id": deployment_id,
            "logs": "Mock deployment: no container logs available.",
        }
