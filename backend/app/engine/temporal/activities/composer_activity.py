from temporalio import activity

from app.engine.agents.claude_composer.composer_agent import ComposerAgent

from app.engine.events.event_emitter import emit_event
from app.engine.events.event_schema import BuildEvent

from app.engine.logging.activity_logger import activity_banner

from app.core.observability.errors import capture_error


composer_agent = ComposerAgent()


@activity.defn(name="composer_activity")
async def composer_activity(
    payload: dict
) -> dict:

    activity_banner(
        "composer",
        payload
    )

    build_spec = payload.get(
        "build_spec",
        {}
    )

    asset_manifest = payload.get(
        "asset_manifest",
        {}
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
                "Missing build_id"
            )

        if not asset_manifest:
            raise ValueError(
                "Missing asset_manifest"
            )

        # =========================
        # START EVENT
        # =========================

        await emit_event(
            BuildEvent(
                event_type="agent_started",
                build_id=build_id,
                agent="composer",
                status="active",
                progress=10,
                message="Starting Claude 3D composition"
            )
        )

        # =========================
        # COMPOSE SCENE
        # =========================

        result = composer_agent.compose_scene(
            build_spec=build_spec,
            asset_manifest=asset_manifest,
        )

        # =========================
        # COMPLETE EVENT
        # =========================

        await emit_event(
            BuildEvent(
                event_type="agent_complete",
                build_id=build_id,
                agent="composer",
                status="complete",
                progress=100,
                message="3D scene composition completed"
            )
        )

        print(
            "[COMPOSER AGENT] Scene generated successfully"
        )

        return result

    except Exception as e:

        capture_error(
            e,
            {
                "activity": "composer",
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
                agent="composer",
                status="error",
                progress=0,
                message=str(e)
            )
        )

        print(
            "[COMPOSER ACTIVITY ERROR]",
            str(e)
        )

        raise