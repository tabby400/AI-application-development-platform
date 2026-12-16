from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.supabase import platform_client


class PlanEnforcementMiddleware(BaseHTTPMiddleware):
    """
    Blocks or allows requests based on user subscription plan.
    free | pro | elite

    Runs AFTER auth middleware.
    """

    async def dispatch(self, request: Request, call_next):

        path = request.url.path

        # =================================================
        # 0. ALLOW CORS PREFLIGHT (CRITICAL FOR FRONTEND)
        # =================================================
        if request.method == "OPTIONS":
            return await call_next(request)

        # =================================================
        # 1. PUBLIC ROUTES (NO AUTH REQUIRED)
        # =================================================
        if path in ["/", "/health", "/docs", "/openapi.json"]:
            return await call_next(request)

        # =================================================
        # 2. SKIP SYSTEM + AUTH + BILLING ROUTES
        # =================================================
        if (
            path.startswith("/auth")
            or path.startswith("/platform/billing")
            or path.startswith("/platform/webhooks")
            or path.startswith("/versions")  # allow version testing
        ):
            return await call_next(request)

        # =================================================
        # 2.5 SKIP PREVIEW ROUTES (FIX FOR IFRAME)
        # =================================================
        if path.startswith("/preview"):
            return await call_next(request)

        # =================================================
        # 3. TEMP DEV BYPASS (BUILD SYSTEM TESTING)
        # =================================================
        if path.startswith("/build"):
            # ⚠️ TEMPORARY:
            # We bypass plan enforcement while testing:
            # - Temporal workflows
            # - Versioning system (B-17)
            # - Build pipeline stability
            #
            # IMPORTANT:
            # REMOVE THIS once auth + billing enforcement is stable.
            return await call_next(request)

        # =================================================
        # 4. GET USER (REQUIRES AUTH MIDDLEWARE)
        # =================================================
        user = getattr(request.state, "user", None)

        if not user:
            raise HTTPException(
                status_code=401,
                detail="Unauthorized (no request.state.user found)"
            )

        user_id = user["id"]

        # =================================================
        # 5. FETCH PLAN FROM SUPABASE
        # =================================================
        result = (
            platform_client
            .schema("platform")
            .table("users")
            .select("plan")
            .eq("id", user_id)
            .execute()
        )

        if not result.data:
            raise HTTPException(status_code=404, detail="User not found")

        plan = result.data[0]["plan"]

        # attach for downstream usage
        request.state.plan = plan

        # =================================================
        # 6. FEATURE GATING RULES (POST-TESTING LOGIC)
        # =================================================
        # NOTE:
        # This will ONLY become active after /build bypass is removed
        if path.startswith("/build") and plan == "FREE":
            raise HTTPException(
                status_code=403,
                detail="Upgrade to PRO to use builds"
            )

        return await call_next(request)