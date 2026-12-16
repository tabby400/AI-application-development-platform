from temporalio import activity
from typing import Dict, Any

from app.engine.agents.database.database_agent import DatabaseAgent
from app.engine.models.build_spec import BuildSpec

from app.engine.events.event_emitter import emit_event
from app.engine.events.event_schema import BuildEvent

from app.engine.logging.activity_logger import activity_banner
# error caprure in sentry
from app.core.observability.errors import capture_error

from app.engine.db.repository import (
    start_agent_run,
    finish_agent_run,
    update_build_status,
)

database_agent = DatabaseAgent()


@activity.defn(name="generate_database")
async def database_activity(payload: Dict[str, Any]) -> Dict[str, Any]:

    activity_banner("database", payload)

    # =====================================================
    # VALIDATION (CRITICAL FIX)
    # =====================================================
    if not isinstance(payload, dict):
        raise ValueError(f"Database expected dict, got {type(payload)}")

    if "build_id" not in payload:
        raise ValueError(f"Missing build_id in database payload keys={list(payload.keys())}")

    # =====================================================
    # PARSE SPEC
    # =====================================================
    spec = BuildSpec.model_validate(payload)
    build_id = spec.build_id

    run_id = None

    try:
        # =====================================================
        # DB: START RUN
        # =====================================================
        run_id = start_agent_run(build_id, "database")

        update_build_status(build_id, "running")

      
        # =====================================================
        # GENERATE DATABASE
        # =====================================================
        result = database_agent.generate(spec)

        artifact = result.get("artifact", {})

        

        # =====================================================
        # DB: FINISH RUN
        # =====================================================
        finish_agent_run(run_id, status="complete")

        return {
            "agent": "database",
            "artifact": artifact
        }

    except Exception as e:
        capture_error(
            e,
            {
                "activity": "database",
                "build_id": build_id,
            }
        )

        await emit_event(
            BuildEvent(
                event_type="agent_error",
                build_id=build_id,
                agent="database",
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

        print("[DATABASE ACTIVITY ERROR]", str(e))
        raise