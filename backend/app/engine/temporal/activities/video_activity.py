from temporalio import activity

from app.engine.agents.video.video_agent import VideoAgent

from app.engine.events.event_emitter import emit_event
from app.engine.events.event_schema import BuildEvent

from app.engine.logging.activity_logger import activity_banner

from app.core.observability.errors import capture_error


video_agent = VideoAgent()


@activity.defn(name="video_activity")
async def video_activity(
    asset_manifest: dict
) -> dict:

    activity_banner(
        "video",
        asset_manifest
    )


    build_id = asset_manifest.get(
        "build_id"
    )


    try:

        # =========================
        # VALIDATION
        # =========================

        if not build_id:
            raise ValueError(
                "Missing build_id in asset manifest"
            )


        if "assets" not in asset_manifest:
            raise ValueError(
                "Missing assets in asset manifest"
            )


        # =========================
        # START EVENT
        # =========================

        await emit_event(
            BuildEvent(
                event_type="agent_started",
                build_id=build_id,
                agent="video",
                status="active",
                progress=10,
                message="Starting video generation"
            )
        )


        # =========================
        # GENERATE VIDEOS
        # =========================

        generated_assets = []

        animated_assets = video_agent.get_animated_assets(
            asset_manifest
        )


        total_assets = len(
            animated_assets
        )


        completed = 0


        for asset in animated_assets:

            result = video_agent.generate_video(
                asset
            )

            generated_assets.append(
                result
            )


            completed += 1


            progress = (
                int(
                    (completed / total_assets) * 80
                )
                if total_assets > 0
                else 90
            )


            await emit_event(
                BuildEvent(
                    event_type="agent_progress",
                    build_id=build_id,
                    agent="video",
                    status="active",
                    progress=progress,
                    message=f"Generated video for {asset.get('id')}"
                )
            )


        # =========================
        # COMPLETE EVENT
        # =========================

        await emit_event(
            BuildEvent(
                event_type="agent_complete",
                build_id=build_id,
                agent="video",
                status="complete",
                progress=100,
                message="Video generation completed"
            )
        )


        print(
            "[VIDEO AGENT] Videos generated successfully"
        )


        return {
            "build_id": build_id,
            "generated_videos": generated_assets
        }



    except Exception as e:


        capture_error(
            e,
            {
                "activity": "video",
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
                agent="video",
                status="error",
                progress=0,
                message=str(e)
            )
        )


        print(
            "[VIDEO ACTIVITY ERROR]",
            str(e)
        )


        raise