from temporalio import activity
from typing import Dict, Any

from app.engine.agents.backend.backend_agent import BackendAgent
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

backend_agent = BackendAgent()


@activity.defn(name="generate_backend")
async def backend_activity(payload: Dict[str, Any]) -> Dict[str, Any]:

    activity_banner("backend", payload)

    # =====================================================
    # VALIDATION (CRITICAL FIX)
    # =====================================================
    if not isinstance(payload, dict):
        raise ValueError(f"Backend expected dict, got {type(payload)}")

    if "build_id" not in payload:
        raise ValueError(f"Missing build_id in backend payload: {list(payload.keys())}")

    # =====================================================
    # SPEC PARSE
    # =====================================================
    spec = BuildSpec.model_validate(payload)
    build_id = spec.build_id

    run_id = None

    try:
        # =====================================================
        # DB: START RUN
        # =====================================================
        run_id = start_agent_run(build_id, "backend")

        # Optional but safe
        update_build_status(build_id, "running")


        # =====================================================
        # GENERATE BACKEND
        # =====================================================
        result = backend_agent.generate(spec)

        artifact = result.get("artifact", {})

       

        # =====================================================
        # DB: FINISH RUN
        # =====================================================
        finish_agent_run(run_id, status="complete")

        return {
            "agent": "backend",
            "artifact": artifact
        }

    except Exception as e:
        capture_error(
            e,
            {
                "activity": "backend",
                "build_id": build_id,
            }
        )

        await emit_event(
            BuildEvent(
                event_type="agent_error",
                build_id=build_id,
                agent="backend",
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

        print("[BACKEND ACTIVITY ERROR]", str(e))
        raise