import asyncio
from app.engine.events.event_schema import BuildEvent


def safe_emit(event: BuildEvent) -> None:
    try:
        from app.engine.events.event_emitter import emit_event

        loop = asyncio.get_event_loop()

        if loop.is_running():
            asyncio.create_task(emit_event(event))
        else:
            loop.run_until_complete(emit_event(event))

    except RuntimeError:
        asyncio.run(emit_event(event))

    except Exception as e:
        print(f"[SAFE_EMIT ERROR] {e}")