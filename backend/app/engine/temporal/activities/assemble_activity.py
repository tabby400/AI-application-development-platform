from temporalio import activity
from typing import Dict, Any

from app.engine.assembler.project_assembler import assembler
from app.engine.models.build_spec import BuildSpec

from app.engine.events.event_emitter import emit_event
from app.engine.events.event_schema import BuildEvent

from app.engine.logging.activity_logger import activity_banner

from app.engine.db.repository import (
    start_agent_run,
    finish_agent_run,
    update_build_status,
)


@activity.defn(name="assemble")
async def assemble_activity(
    payload: Dict[str, Any]
) -> Dict[str, Any]:

    activity_banner(
        "assembler",
        payload
    )

    build_id = payload.get(
        "build_id",
        "unknown"
    )

    spec_raw = payload.get(
        "spec"
    )

    ui = payload.get(
        "ui"
    )

    backend = payload.get(
        "backend"
    )

    database = payload.get(
        "database"
    )

    media = payload.get(
        "media"
    )

    # NEW:
    # Claude 3D Composer output
    composer_output = payload.get(
        "composer_output"
    )


    if not spec_raw:
        raise ValueError(
            "Missing BuildSpec in assemble payload"
        )


    if not all(
        [
            ui,
            backend,
            database
        ]
    ):
        raise ValueError(
            "Missing required build components for assembly"
        )


    spec = BuildSpec.model_validate(
        spec_raw
    )


    run_id = None


    try:

        # DB: START RUN

        run_id = start_agent_run(
            build_id,
            "assembler"
        )

        update_build_status(
            build_id,
            "running"
        )


        # EVENT: STARTED

        await emit_event(
            BuildEvent(
                event_type="agent_started",
                build_id=build_id,
                agent="assembler",
                status="active",
                progress=95,
                message="Assembling final project..."
            )
        )



        # =========================
        # ASSEMBLY STEP (PURE)
        # =========================

        result = assembler.assemble(

            spec=spec,

            ui=ui,

            backend=backend,

            database=database,

            build_id=build_id,

            media=media,

            # NEW:
            # Pass Claude Composer scene output

            composer_output=composer_output,

        )


        if not isinstance(
            result,
            dict
        ):
            raise ValueError(
                "Assembler must return a dict"
            )


        # ❌ NO PATCHING HERE
        # DevOps owns output_path + env completely



        # EVENT: COMPLETE

        await emit_event(
            BuildEvent(
                event_type="agent_complete",
                build_id=build_id,
                agent="assembler",
                status="complete",
                progress=100,
                message="Project assembled successfully"
            )
        )


        finish_agent_run(
            run_id,
            status="complete"
        )


        return result



    except Exception as e:


        await emit_event(
            BuildEvent(
                event_type="agent_error",
                build_id=build_id,
                agent="assembler",
                status="error",
                progress=95,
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

            except:
                pass


        update_build_status(
            build_id,
            "failed"
        )


        print(
            "[ASSEMBLER ERROR]",
            str(e)
        )

        raise