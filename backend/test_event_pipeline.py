import asyncio
from app.engine.events.event_emitter import emit_event
from app.engine.events.event_schema import BuildEvent


async def test():
    event = BuildEvent(
        event_type="agent_started",
        build_id="test-build-123",
        agent="backend",
        status="active",
        progress=10,
        message="Backend agent started"
    )

    await emit_event(event)
    print("event sent")

asyncio.run(test())