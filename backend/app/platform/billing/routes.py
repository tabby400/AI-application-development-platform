from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.platform.billing.service import BillingService

router = APIRouter(
    prefix="/platform/billing",
    tags=["Billing"]
)


class CheckoutRequest(BaseModel):
    plan: str = Field(
        ...,
        description="Subscription plan selected by the user. Allowed values: PRO or ELITE.",
        example="PRO"
    )


@router.post(
    "/checkout",
    summary="Create Stripe checkout session",
    description="""
Creates a Stripe checkout session for subscription billing.

This endpoint:
- Accepts a subscription plan (PRO or ELITE)
- Creates a Stripe customer if needed
- Generates a Stripe subscription checkout session
- Returns a Stripe payment URL for redirection
""",
    response_description="Stripe checkout URL used to complete payment"
)
async def create_checkout(payload: CheckoutRequest):

    try:
        user = {
            "id": "14080bfb-30c0-4afa-a721-344c8d06596c",
            "email": "peggyrose662@gmail.com"
        }

        url = BillingService.create_checkout_session(
            user_id=user["id"],
            email=user["email"],
            plan=payload.plan
        )

        return {"url": url}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))