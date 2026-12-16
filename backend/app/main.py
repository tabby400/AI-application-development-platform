
import os
import fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse


from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.core.config import APP_NAME
from app.core.supabase import platform_client #  this is for superbase connection
from app.platform.api.auth import router as auth_router

from temporalio.client import Client
from app.engine.temporal.workflows import BuildWorkflow
from app.engine.models.build_request import BuildRequest

# websocket
from app.api.websocket_gateway import router as ws_router

# stripe 
from app.platform.billing.routes import router as billing_router
from app.platform.billing.webhook import router as billing_webhook_router

from app.platform.middleware.plan_middleware import PlanEnforcementMiddleware

#media ai
from app.engine.api.media_routes import router as media_router

# version 
from app.engine.api.version_routes import router as version_router

# sentry
from app.core.observability.sentry import init_sentry

# posthog (FIXED IMPORT)
from app.core.observability.posthog import init_posthog, track

from app.engine.events.redis_client import redis_client


app = FastAPI(title=APP_NAME)
@app.on_event("startup")
async def test_redis():
    print("REDIS URL:", redis_client.connection_pool.connection_kwargs)
    print("PING:", await redis_client.ping())
init_sentry()
init_posthog()

#  here is rate limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter


# cors 
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# handling errors when it comes to rate limiting
@app.exception_handler(RateLimitExceeded)
def rate_limit_handler(request: Request, exc):
    return JSONResponse(
        status_code=429,
        content={"error": "Too many requests. Slow down."}
    )


# root route
@app.get("/")
def root():
    return {"message": f"{APP_NAME} Running"}


# health status route with rate limiting
@app.get(
    "/health",
    summary="Health check",
    description="Simple endpoint to verify that the API service is running.",
    response_description="Service health status"
)
@limiter.limit("5/minute")  # max 5 req per minute
def health(request: Request):
    return {"status": "healthy"}


# supabase testing connection... REMOVE after production
@app.get("/supabase-test")
def supabase_test():
    
    return {
        "status": "connected",
        "client_initialized": platform_client is not None
    }


# registering routers
app.include_router(auth_router)
app.include_router(ws_router)
app.include_router(billing_router)
app.include_router(billing_webhook_router)
app.add_middleware(PlanEnforcementMiddleware)
app.include_router(version_router)
app.include_router(media_router)

# build
@app.post(
    "/build",
    summary="Trigger AI build pipeline",
    description="Starts a Temporal workflow that generates frontend, backend, database, security, testing, and deployment layers.",
    response_description="Returns a build_id used to track progress via WebSocket or API polling"
)
async def build_app(body: BuildRequest):

    temporal_address = os.getenv(
        "TEMPORAL_ADDRESS",
        "localhost:7233"
    )

    client = await Client.connect(temporal_address)

    import uuid
    build_id = f"build-{uuid.uuid4()}"

    #  POSTHOG: build started
    track(
        event="build_started",
        distinct_id=build_id,
        properties={
            "prompt": body.prompt,
            "source": "api"
        }
    )

    build_input = {
        "build_id": build_id,
        "prompt": body.prompt,
        "assets": body.assets
    }

    try:
        await client.start_workflow(
            BuildWorkflow.run,
            args=[build_input],
            id=build_id,
            task_queue="veyron-build-queue",
        )
    except Exception as e:

        #  POSTHOG: build failed
        track(
            event="build_failed",
            distinct_id=build_id,
            properties={
                "error": str(e),
                "stage": "workflow_start"
            }
        )
        raise

    return {
        "success": True,
        "build_id": build_id
    }
