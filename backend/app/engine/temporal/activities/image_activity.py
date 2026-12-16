from temporalio import activity

from app.engine.agents.image.image_agent import ImageAgent

from app.engine.events.event_emitter import emit_event
from app.engine.events.event_schema import BuildEvent
from app.engine.logging.activity_logger import activity_banner

from app.core.observability.errors import capture_error


image_agent = ImageAgent()


@activity.defn(name="image_activity")
async def image_activity(
    build_spec: dict
) -> dict:

    activity_banner(
        "image",
        build_spec
    )

    build_id = build_spec.get(
        "build_id"
    )

    try:

        # =========================
        # VALIDATION
        # =========================

        if not build_id:
            raise ValueError(
                "Missing build_id in BuildSpec"
            )


        if "media_plan" not in build_spec:
            raise ValueError(
                "Missing media_plan in BuildSpec"
            )


        # =========================
        # START EVENT
        # =========================

        await emit_event(
            BuildEvent(
                event_type="agent_started",
                build_id=build_id,
                agent="image",
                status="active",
                progress=10,
                message="Starting image generation"
            )
        )


        # =========================
        # GENERATE IMAGES
        # =========================

        result = image_agent.generate_images(
            build_spec
        )


        # =========================
        # COMPLETE EVENT
        # =========================

        await emit_event(
            BuildEvent(
                event_type="agent_complete",
                build_id=build_id,
                agent="image",
                status="complete",
                progress=100,
                message="Image generation completed"
            )
        )


        print(
            "[IMAGE AGENT] Images generated successfully"
        )


        return result



    except Exception as e:


        capture_error(
            e,
            {
                "activity": "image",
                "build_id": build_id
            }
        )


        await emit_event(
            BuildEvent(
                event_type="agent_error",
                build_id=(
                    build_id
                    if build_id
                    else "unknown"
                ),
                agent="image",
                status="error",
                progress=0,
                message=str(e)
            )
        )


        print(
            "[IMAGE AGENT ERROR]",
            str(e)
        )


        raise