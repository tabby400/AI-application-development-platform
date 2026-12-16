import os
from temporalio import activity
import posthog


POSTHOG_API_KEY = os.getenv("POSTHOG_API_KEY")
POSTHOG_HOST = os.getenv("POSTHOG_HOST")


def track_event(event: str, build_id: str, properties: dict):
    if not POSTHOG_API_KEY:
        return

    posthog.capture(
        distinct_id=build_id,
        event=event,
        properties=properties,
    )


@activity.defn
async def build_completed_analytics(payload: dict):
    build_id = payload["build_id"]

    deployment = payload.get("deployment", {})
    security = payload.get("security", {})
    testing = payload.get("testing", {})

    track_event(
        event="build_completed",
        build_id=build_id,
        properties={
            "status": "success",
            "url": deployment.get("url"),
            "security_score": security.get("score"),
            "tests_passed": testing.get("status") == "success",
        },
    )

    return {"tracked": True}