from temporalio import activity
from typing import Dict, Any

from app.engine.agents.testing.testing_agent import TestingAgent
from app.engine.models.build_spec import BuildSpec

from app.engine.events.event_emitter import emit_event
from app.engine.events.event_schema import BuildEvent

from app.engine.logging.activity_logger import activity_banner
# error capture sentry
from app.core.observability.errors import capture_error

from app.engine.db.repository import (
    start_agent_run,
    finish_agent_run,
)


@activity.defn(name="testing_activity")
async def testing_activity(spec: Dict[str, Any]) -> Dict[str, Any]:

    activity_banner("testing", spec)

    spec = BuildSpec.model_validate(spec)
    build_id = spec.build_id

    agent = TestingAgent()
    run_id = None

    try:
        # =====================================================
        # DB: START RUN
        # =====================================================
        run_id = start_agent_run(build_id, "testing")

        # =====================================================
        # EVENT: STARTED
        # =====================================================
        await emit_event(
            BuildEvent(
                event_type="agent_started",
                build_id=build_id,
                agent="testing",
                status="active",
                progress=80,
                message="Testing started"
            )
        )

        # =====================================================
        # RUN AGENT
        # =====================================================
        result = agent.generate(spec)
        artifact = result.get("artifact", {})

        coverage = artifact.get("coverage", 0)
        failures = artifact.get("failures", [])
        recommendations = artifact.get("recommendations", [])
        status = artifact.get("status", "fail")

        # =====================================================
        # EVENT: COMPLETE
        # =====================================================
        await emit_event(
            BuildEvent(
                event_type="agent_complete",
                build_id=build_id,
                agent="testing",
                status="complete",
                progress=90,
                message=f"Testing completed (coverage: {coverage}%)"
            )
        )

        # =====================================================
        # DB: FINISH RUN
        # =====================================================
        finish_agent_run(run_id, status="complete")

        return {
            "agent": "testing",
            "coverage": coverage,
            "status": status,
            "failures": failures,
            "recommendations": recommendations,
            "message": f"Testing completed (coverage: {coverage}%)",
        }

    except Exception as e:
        capture_error(
            e,
            {
                "activity": "testing",
                "build_id": build_id,
            }
        )

        await emit_event(
            BuildEvent(
                event_type="agent_error",
                build_id=build_id,
                agent="testing",
                status="error",
                progress=0,
                message=str(e)
            )
        )

        if run_id:
            try:
                finish_agent_run(run_id, status="failed", error=str(e))
            except:
                pass

        print(f"[TESTING ERROR] {e}")
        raise