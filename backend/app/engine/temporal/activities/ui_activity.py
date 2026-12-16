from temporalio import activity
from typing import Dict, Any

from app.engine.agents.ui.ui_agent import UIAgent
from app.engine.models.build_spec import BuildSpec

from app.engine.events.event_emitter import emit_event
from app.engine.events.event_schema import BuildEvent

from app.engine.logging.activity_logger import activity_banner
# error capture sentry
from app.core.observability.errors import capture_error

from app.engine.db.repository import (
    start_agent_run,
    finish_agent_run,
    update_build_status,
)

ui_agent = UIAgent()


@activity.defn(name="generate_frontend")
async def generate_frontend(payload: Dict[str, Any]) -> Dict[str, Any]:

    activity_banner("ui", payload)

    # =====================================================
    # SAFETY: enforce correct input
    # =====================================================
    if not isinstance(payload, dict):
        raise ValueError(f"UI expected dict payload, got {type(payload)}")

    if "build_id" not in payload:
        raise ValueError(f"Missing build_id in UI payload keys={list(payload.keys())}")

    # =====================================================
    # BUILD SPEC
    # =====================================================
    spec = BuildSpec.model_validate(payload)
    build_id = spec.build_id

    run_id = None

    try:
        # =====================================================
        # DB: START RUN
        # =====================================================
        run_id = start_agent_run(build_id, "ui")

        # ⚠️ IMPORTANT: DO NOT overwrite whole build here repeatedly
        update_build_status(build_id, "running")

      

        # =====================================================
        # GENERATE FRONTEND
        # =====================================================
        result = await ui_agent.generate(spec)

        artifact = result.get("artifact", {})

    
        # =====================================================
        # DB: FINISH RUN (IMPORTANT FIX)
        # =====================================================
        finish_agent_run(run_id, status="complete")

        return {
            "agent": "ui",
            "artifact": artifact
        }

    except Exception as e:
        capture_error(
            e,
            {
                "activity": "ui",
                "build_id": build_id,
            }
        )

        await emit_event(
            BuildEvent(
                event_type="agent_error",
                build_id=build_id,
                agent="ui",
                status="error",
                progress=20,
                message=str(e)
            )
        )

        if run_id:
            try:
                finish_agent_run(run_id, status="failed", error=str(e))
            except:
                pass

        update_build_status(build_id, "failed")

        print("[UI ERROR]", str(e))
        raise