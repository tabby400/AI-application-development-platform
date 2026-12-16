from typing import Any, Dict
import json
from temporalio import activity

from app.engine.events.event_emitter import emit_event
from app.engine.events.event_schema import BuildEvent


@activity.defn(name="emit_event_activity")
async def emit_event_activity(event: Any) -> Dict[str, Any]:
    """
    Temporal-safe event emitter activity.

    Fixes:
    - Handles dict OR JSON string input
    - Prevents "Expected dict, got str" failure
    - Ensures BuildEvent validation safety
    """

    try:
        # -----------------------------
        # NORMALIZE INPUT TYPE
        # -----------------------------
        if isinstance(event, str):
            event = json.loads(event)

        if not isinstance(event, dict):
            raise TypeError(f"Invalid event type: {type(event)}")

        # -----------------------------
        # VALIDATE EVENT
        # -----------------------------
        event_obj = BuildEvent(**event)

        # -----------------------------
        # EMIT EVENT
        # -----------------------------
        await emit_event(event_obj)

        return {
            "status": "ok",
            "emitted": True
        }

    except Exception as e:
        capture_error(
            e,
            {
                "activity": "emit_event",
                "event_type": event.get("event_type") if isinstance(event, dict) else "unknown",
            }
        )
        # Never crash silently inside Temporal
        return {
            "status": "error",
            "emitted": False,
            "message": str(e)
        }