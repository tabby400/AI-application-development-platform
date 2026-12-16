from typing import Dict, Any
from datetime import datetime, timezone

from app.engine.storage.artifacts import save_artifact
from app.engine.deployment.factory import get_deployment_provider
from app.engine.materializer.build_materializer import materializer


class DevOpsAgent:

    async def generate(self, payload: Dict[str, Any]) -> Dict[str, Any]:

        build_id = payload["build_id"]
        spec = payload.get("spec")
        assembled = payload["assembled"]

        build_path = f"/tmp/veyron/builds/{build_id}/deploy"

        env = assembled.get("env") or {"PORT": "8000"}

        # -----------------------------
        # STEP 1: MATERIALIZE APP
        # -----------------------------
        materializer.materialize(
            assembled=assembled,
            build_path=build_path,
        )

        # -----------------------------
        # STEP 2: DEPLOY (MOCK OR REAL PROVIDER)
        # -----------------------------
        provider = get_deployment_provider()

        result = await provider.deploy(
            build_id=build_id,
            build_path=build_path,
            env=env,
        )

        # -----------------------------
        # STEP 3: EXTRACT URL
        # -----------------------------
        deployment_url = (
            result.get("deployment_url")
            or result.get("url")
            or result.get("preview_url")
        )

        if not deployment_url:
            raise ValueError(f"No deployment URL returned: {result}")

        deployment_url = deployment_url.strip()

        # -----------------------------
        # STEP 4: VALIDATE URL
        # -----------------------------
        environment = payload.get("environment", "development")

        is_local = (
            "127.0.0.1" in deployment_url
            or "localhost" in deployment_url
        )

        if environment == "production" and is_local:
            raise ValueError(
                f"Invalid deployment URL in production: {deployment_url}"
            )

        # -----------------------------
        # STEP 5: NORMALIZE RESULT
        # -----------------------------
        result["deployment_url"] = deployment_url
        result["url"] = deployment_url
        result["preview_url"] = deployment_url

        result.setdefault("deployment_id", build_id)
        result.setdefault("status", "success")
        result.setdefault("provider", "mock")

        result["timestamp"] = datetime.now(timezone.utc).isoformat()

        # -----------------------------
        # STEP 6: STORE ARTIFACT
        # -----------------------------
        storage = save_artifact(
            build_id=build_id,
            agent="devops",
            data=result,
        )

        # -----------------------------
        # FINAL RETURN (FIXED CONTRACT)
        # -----------------------------
        return {
            "artifact": result,   # ✅ REQUIRED for activity
            "storage": storage,
            "deployment_url": deployment_url,
            "url": deployment_url,
            "preview_url": deployment_url,
            "status": "success",
            "build_id": build_id
        }