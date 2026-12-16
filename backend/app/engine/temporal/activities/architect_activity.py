from temporalio import activity

from app.engine.agents.architect.architect_agent import ArchitectAgent
from app.engine.models.build_spec import BuildSpec

from app.engine.events.event_emitter import emit_event
from app.engine.events.event_schema import BuildEvent
from app.engine.logging.activity_logger import activity_banner

# error capture sentry agents
from app.core.observability.errors import capture_error

from app.engine.db.repository import (
    create_build,
    save_build_spec,
    start_agent_run,
    finish_agent_run,
    update_build_status,
)


architect = ArchitectAgent()


@activity.defn(name="architect_activity")
async def architect_activity(payload: dict) -> dict:

    activity_banner("architect", payload)

    run_id = None

    try:

        # =========================
        # VALIDATION (STRICT)
        # =========================

        if not isinstance(payload, dict):
            raise ValueError(
                f"Expected dict payload, got {type(payload)}"
            )


        build_id = payload.get("build_id")
        project_id = payload.get("project_id")
        prompt = payload.get("prompt")

        # MEDIA PIPELINE
        # Optional because users may upload nothing
        asset_manifest = payload.get(
            "asset_manifest",
            []
        )


        missing = []

        if not build_id:
            missing.append("build_id")

        if not project_id:
            missing.append("project_id")

        if not prompt:
            missing.append("prompt")


        if missing:
            raise ValueError(
                f"Missing required keys: {missing}"
            )


        # =========================
        # DB: START RUN
        # =========================

        run_id = start_agent_run(
            build_id,
            "architect"
        )


        update_build_status(
            build_id,
            "running"
        )


        # =========================
        # EVENT: STARTED
        # =========================

        await emit_event(
            BuildEvent(
                event_type="agent_started",
                build_id=build_id,
                agent="architect",
                status="active",
                progress=5,
                message="Generating BuildSpec..."
            )
        )


        # =========================
        # ARCHITECT GENERATES BUILDSPEC
        #
        # Payload now contains:
        # - prompt
        # - uploaded asset manifest
        # - build information
        #
        # ArchitectAgent creates:
        # BuildSpec.media_plan
        # =========================

        spec_dict = architect.generate_build_spec(
            payload
        )


        validated = BuildSpec.model_validate(
            spec_dict
        )


        # =========================
        # DB: CREATE BUILD + SPEC
        # =========================

        create_build(
            build_id=build_id,
            project_id=project_id,
            spec=validated.model_dump(),
        )


        save_build_spec(
            build_id=build_id,
            spec_json=validated.model_dump(),
        )


        # =========================
        # DB: FINISH RUN
        # =========================

        if run_id:

            finish_agent_run(
                run_id,
                status="complete"
            )


        # =========================
        # EVENT: COMPLETE
        # =========================

        await emit_event(
            BuildEvent(
                event_type="agent_complete",
                build_id=build_id,
                agent="architect",
                status="complete",
                progress=100,
                message="Architect agent completed successfully",
            )
        )


        print(
            "[ARCHITECT] BuildSpec created successfully"
        )


        return validated.model_dump()



    except Exception as e:


        capture_error(
            e,
            {
                "activity": "architect",
                "build_id": payload.get("build_id"),
                "project_id": payload.get("project_id"),
            }
        )


        build_id = payload.get(
            "build_id"
        )


        await emit_event(
            BuildEvent(
                event_type="agent_error",
                build_id=(
                    build_id
                    if build_id
                    else "unknown"
                ),
                agent="architect",
                status="error",
                progress=0,
                message=str(e),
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



        if build_id:

            update_build_status(
                build_id,
                "failed"
            )


        print(
            "[ARCHITECT ERROR]",
            str(e)
        )


        raise