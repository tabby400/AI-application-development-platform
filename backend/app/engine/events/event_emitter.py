from datetime import datetime, timezone
from app.engine.events.redis_client import redis_client
from app.engine.events.stream_keys import build_stream_key
from app.engine.events.event_schema import BuildEvent


def safe(value):
    """
    Redis Streams cannot accept None.
    Convert only safe primitives.
    """
    if value is None:
        return ""
    return str(value)


async def emit_event(event: BuildEvent):
    event_data = event.model_dump(mode="json")

    if not event_data.get("timestamp"):
        event_data["timestamp"] = datetime.now(timezone.utc).isoformat()

    stream_key = build_stream_key(event_data["build_id"])

    print("EMIT STREAM KEY:", stream_key)
    print("EMIT EVENT:", event_data)

    payload = {
        "event_type": safe(event_data.get("event_type")),
        "build_id": safe(event_data.get("build_id")),
        "agent": safe(event_data.get("agent")),
        "status": safe(event_data.get("status")),
        "progress": safe(event_data.get("progress")),
        "message": safe(event_data.get("message")),
        "timestamp": safe(event_data.get("timestamp")),
    }

    #  ALWAYS include deployment_url key (is important as is used in frontend)
    payload["deployment_url"] = safe(event_data.get("deployment_url"))

    await redis_client.xadd(stream_key, payload)