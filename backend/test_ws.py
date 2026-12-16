import asyncio
from fastapi import FastAPI, WebSocket
from redis.asyncio import Redis

app = FastAPI()

redis = Redis.from_url("redis://localhost:6379", decode_responses=True)

BUILD_ID = "test-123"
STREAM_KEY = f"build:{BUILD_ID}:events"

@app.websocket("/ws/{build_id}")
async def ws(websocket: WebSocket, build_id: str):
    await websocket.accept()

    last_id = "$"

    print("WS CONNECTED:", STREAM_KEY)

    while True:
        response = await redis.xread(
            {STREAM_KEY: last_id},
            block=5000,
            count=10
        )

        if not response:
            continue

        for _, messages in response:
            for message_id, data in messages:
                last_id = message_id

                print("WS STREAM KEY:", STREAM_KEY, data)

                await websocket.send_json(data)