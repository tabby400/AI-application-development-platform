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

        
        #  ALLOW CORS PREFLIGHT CRITICAL FOR FRONTEND
       
        if request.method == "OPTIONS":
            return await call_next(request)

        
        #  PUBLIC ROUTES (NO AUTH REQUIRED)
       
        if path in ["/", "/health", "/docs", "/openapi.json"]:
            return await call_next(request)

        
        #  SKIP SYSTEM WITH AUTH WITH BILLING ROUTES
       
        if (
            path.startswith("/auth")
            or path.startswith("/platform/billing")
            or path.startswith("/platform/webhooks")
            or path.startswith("/versions")  # allow version testing
        ):
            return await call_next(request)

       
        #  SKIP PREVIEW ROUTES FIX FOR IFRAME
       
        if path.startswith("/preview"):
            return await call_next(request)

       
        #  TEMP DEV BYPASS (BUILD SYSTEM TESTING)
       
        if path.startswith("/build"):
            #  THIS IS TEMPORARY
            # We bypass plan enforcement while testing:
            # Temporal workflows
            #  Versioning system (B-17)
            #  Build pipeline stability
            #
            # IMPORTANT:
            # REMOVE THIS once auth WITH billing enforcement ibecomes stable.
            return await call_next(request)

        
        #  GET USER REQUIRES AUTH MIDDLEWARE
       
        user = getattr(request.state, "user", None)

        if not user:
            raise HTTPException(
                status_code=401,
                detail="Unauthorized (no request.state.user found)"
            )

        user_id = user["id"]

        
        #  FETCH PLAN FROM SUPABASE
       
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

        
        #  FEATURE GATING RULES (POST-TESTING LOGIC)

        # NOTE:
        # This will ONLY become active after /build bypass is removed
        if path.startswith("/build") and plan == "FREE":
            raise HTTPException(
                status_code=403,
                detail="Upgrade to PRO to use builds"
            )

        return await call_next(request)