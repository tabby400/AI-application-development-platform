import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from redis.asyncio import Redis

from app.core.config import REDIS_URL
from app.engine.events.stream_keys import build_stream_key

router = APIRouter()

redis = Redis.from_url(REDIS_URL, decode_responses=True)


@router.websocket("/ws/{build_id}")
async def websocket_endpoint(websocket: WebSocket, build_id: str):

    print("\n========== WS CONNECT ==========")
    print(f"BUILD ID: {build_id}")

    await websocket.accept()

    # 🔥 TEST EVENT (REMOVE LATER IF NEEDED)
    await websocket.send_json({
        "event_type": "test",
        "deployment_url": "http://localhost:8000/docs"
    })

    stream_key = build_stream_key(build_id)
    print("STREAM KEY:", stream_key)

    # ✅ FIX: safer start position
    last_id = "0-0"

    try:
        while True:

            try:
                response = await redis.xread(
                    {stream_key: last_id},
                    block=1000,   # ✅ lower block time = faster responsiveness
                    count=10
                )

            except Exception as e:
                print("REDIS READ ERROR:", e)
                await asyncio.sleep(1)
                continue

            # ✅ no new messages
            if not response:
                continue

            for _, messages in response:
                for message_id, data in messages:

                    if not message_id or not data:
                        continue

                    last_id = message_id

                    # -----------------------------
                    # SAFE PARSING
                    # -----------------------------
                    event_type = (data.get("event_type") or "").strip()

                    if not event_type:
                        continue

                    payload = {
                        "event_type": event_type,
                        "build_id": data.get("build_id"),
                        "agent": data.get("agent"),
                        "status": data.get("status"),
                        "message": data.get("message"),
                        "timestamp": data.get("timestamp"),
                    }

                    # progress safe cast
                    try:
                        if data.get("progress") is not None:
                            payload["progress"] = int(data["progress"])
                    except:
                        payload["progress"] = 0

                    # -----------------------------
                    # URL NORMALIZATION
                    # -----------------------------
                    deployment_url = (
                        data.get("deployment_url")
                        or data.get("url")
                        or data.get("preview_url")
                    )

                    if deployment_url:
                        deployment_url = deployment_url.strip()

                        if deployment_url.startswith("http"):
                            payload["deployment_url"] = deployment_url

                    print("WS SEND:", payload)

                    try:
                        await websocket.send_json(payload)
                    except Exception as e:
                        print("WS SEND ERROR:", e)
                        break

    except WebSocketDisconnect:
        print(f"DISCONNECTED: {build_id}")

    except Exception as e:
        print("WS ERROR:", e)

        try:
            await websocket.send_json({
                "event_type": "error",
                "message": str(e),
                "build_id": build_id
            })
        except:
            pass

    finally:
        print("========== WS CLOSED ==========")