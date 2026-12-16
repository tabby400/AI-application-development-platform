import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.asyncio import AsyncioIntegration

from app.core.config import SENTRY_DSN, ENVIRONMENT


def init_sentry():
    """
    Initialize Sentry for FastAPI and async workers.
    Safe to call once during application startup.
    """

    if not SENTRY_DSN:
        print("[SENTRY] Disabled - no DSN found")
        return

    sentry_sdk.init(
        dsn=SENTRY_DSN,
        traces_sample_rate=1.0,
        integrations=[
            FastApiIntegration(),
            AsyncioIntegration(),
        ],
        environment=ENVIRONMENT,
        release="v1",
    )

    print("[SENTRY] Initialized")