from temporalio import activity
from typing import Dict, Any

from app.engine.agents.security.security_agent import SecurityAgent

from app.engine.events.event_emitter import emit_event
from app.engine.events.event_schema import BuildEvent

from app.engine.logging.activity_logger import activity_banner

# sentry error capture
from app.core.observability.errors import capture_error

from app.engine.db.repository import (
    start_agent_run,
    finish_agent_run,
    update_build_status,
    save_security_score,
)


security_agent = SecurityAgent()


@activity.defn(name="security_activity")
async def security_activity(payload: Dict[str, Any]) -> Dict[str, Any]:

    activity_banner("security", payload)

    build_id = payload.get("build_id", "unknown")
    assembled = payload.get("assembled", {})

    if not assembled:
        raise ValueError("Missing 'assembled' in security_activity payload")

    run_id = None

    try:
        # START DB RUN
        run_id = start_agent_run(build_id, "security")
        update_build_status(build_id, "running")

        await emit_event(
            BuildEvent(
                event_type="agent_started",
                build_id=build_id,
                agent="security",
                status="active",
                progress=60,
                message="Security scan started"
            )
        )

        # RUN SECURITY AGENT
        result = security_agent.generate(
            {
                "build_id": build_id,
                "assembled": assembled
            }
        )

        artifact = result.get("artifact", {})

        if not artifact:
            raise ValueError("Security agent returned empty artifact")


        # DEBUG
        print("\n========== SECURITY ARTIFACT ==========")
        print(artifact)
        print("========================================\n")


        # SAVE SECURITY SCORE
        save_security_score(
            build_id=build_id,
            score=int(artifact.get("security_score", 0)),
            checks_passed=int(artifact.get("checks_passed", 0)),
            checks_failed=int(artifact.get("checks_failed", 0)),
        )


        await emit_event(
            BuildEvent(
                event_type="agent_complete",
                build_id=build_id,
                agent="security",
                status="complete",
                progress=70,
                message=f"Security scan completed (score: {artifact.get('security_score', 0)})"
            )
        )


        # FINISH DB RUN
        if run_id:
            finish_agent_run(
                run_id,
                status="complete"
            )


        return {
            "agent": "security",
            "status": "complete",
            "artifact": artifact
        }


    except Exception as e:

        capture_error(
            e,
            {
                "activity": "security",
                "build_id": build_id,
            }
        )


        await emit_event(
            BuildEvent(
                event_type="agent_error",
                build_id=build_id,
                agent="security",
                status="error",
                progress=0,
                message=str(e)
            )
        )


        if run_id:
            try:
                finish_agent_run(
                    run_id,
                    status="failed",
                    error=str(e)
                )
            except Exception:
                pass


        update_build_status(
            build_id,
            "failed"
        )

        raise