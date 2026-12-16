from temporalio import activity
from typing import Dict, Any

from app.engine.agents.devops.devops_agent import DevOpsAgent
from app.engine.events.event_schema import BuildEvent
from app.engine.events.event_emitter import emit_event
from app.engine.logging.activity_logger import activity_banner

from app.engine.db.repository import (
    start_agent_run,
    finish_agent_run,
    update_build_status,
    create_deployment,
    create_version,
)

devops_agent = DevOpsAgent()


@activity.defn(name="devops_activity")
async def devops_activity(payload: Dict[str, Any]) -> Dict[str, Any]:

    activity_banner("devops", payload)

    if not isinstance(payload, dict):
        raise ValueError("DevOps payload must be dict")

    build_id = payload.get("build_id")
    spec = payload.get("spec")
    assembled = payload.get("assembled")

    if not build_id:
        raise ValueError("Missing build_id")

    if not spec:
        raise ValueError("Missing spec")

    if not assembled:
        raise ValueError("Missing assembled")

    run_id = None

    try:
        # -----------------------------
        # INIT RUN
        # -----------------------------
        run_id = start_agent_run(build_id, "devops")
        update_build_status(build_id, "running")

        await emit_event(BuildEvent(
            event_type="agent_started",
            build_id=build_id,
            agent="devops",
            status="active",
            progress=80,
            message="Deploying application...",
        ))

        # -----------------------------
        # RUN AGENT
        # -----------------------------
        result = await devops_agent.generate({
            "build_id": build_id,
            "spec": spec,
            "assembled": assembled,
        })

        artifact = result.get("artifact")

        if not artifact:
            raise ValueError("Missing artifact from DevOps agent")

        # =============================
        # 🔥 FIX: SAFE URL EXTRACTION
        # =============================
        deployment_url = (
            artifact.get("deployment_url")
            or artifact.get("url")
            or artifact.get("preview_url")
        )

        if not deployment_url:
            raise ValueError(f"Missing deployment_url in artifact: {artifact}")

        deployment_url = deployment_url.strip()

        # -----------------------------
        # DB WRITES
        # -----------------------------
        create_deployment(
            build_id=build_id,
            url=deployment_url,
            subdomain=artifact.get("subdomain", ""),
            status=artifact.get("status", "unknown"),
        )

        create_version(
            build_id=build_id,
            version_num=1,
            artifact_url=deployment_url,
        )

        # -----------------------------
        # 🔥 FINAL EVENT (FIXED CONTRACT)
        # -----------------------------
        await emit_event(BuildEvent(
            event_type="build_complete",
            build_id=build_id,
            agent="devops",
            status="complete",
            progress=100,
            message="Build completed successfully",
            deployment_url=deployment_url,  # ✅ CRITICAL
        ))

        # -----------------------------
        # FINALIZE RUN
        # -----------------------------
        finish_agent_run(run_id, status="complete")
        update_build_status(build_id, "complete")

        # -----------------------------
        # CLEAN RETURN CONTRACT
        # -----------------------------
        return {
            "build_id": build_id,
            "deployment_url": deployment_url,
            "status": "complete"
        }

    except Exception as e:

        await emit_event(BuildEvent(
            event_type="agent_error",
            build_id=build_id,
            agent="devops",
            status="error",
            progress=80,
            message=str(e),
        ))

        if run_id:
            try:
                finish_agent_run(run_id, status="failed", error=str(e))
            except:
                pass

        update_build_status(build_id, "failed")

        print("[DEVOPS ERROR]", str(e))
        raise