import posthog
from typing import Optional, Dict, Any

from app.core.config import POSTHOG_API_KEY, POSTHOG_HOST

_initialized = False


def init_posthog() -> None:
    """
    Initialize PostHog client once at app startup.
    Safe for FastAPI + Temporal workers.
    """

    global _initialized

    if not POSTHOG_API_KEY or not POSTHOG_HOST:
        print("[POSTHOG] Disabled - missing API key or host")
        return

    posthog.api_key = POSTHOG_API_KEY
    posthog.host = POSTHOG_HOST

    _initialized = True
    print("[POSTHOG] Initialized")


def track(
    event: str,
    distinct_id: str,
    properties: Optional[Dict[str, Any]] = None
) -> None:
    """
    Safe event tracking wrapper for Veyron backend.
    Never blocks core execution (important for Temporal + agents).
    """

    if not _initialized:
        return

    try:
        posthog.capture(
            distinct_id=distinct_id,
            event=event,
            properties=properties or {},
        )
    except Exception as e:
        # i shld never crash the system because analytics failed
        print(f"[POSTHOG ERROR] {e}")