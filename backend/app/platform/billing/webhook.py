import stripe
from fastapi import APIRouter, Request, HTTPException

from app.core.config import STRIPE_WEBHOOK_SECRET, STRIPE_ELITE_PRICE_ID
from app.core.supabase import platform_client
from app.platform.billing.stripe_client import stripe

router = APIRouter(prefix="/platform/billing", tags=["Billing"])

endpoint_secret = STRIPE_WEBHOOK_SECRET


@router.post(
    "/webhook",
    summary="Stripe webhook handler",
    description="""
Receives webhook events from Stripe to keep subscription state in sync with the Veyron platform.

This endpoint processes billing events and updates the database accordingly.

Handled events:
- checkout.session.completed → Activates subscription and assigns user plan (PRO / ELITE)
- customer.subscription.updated → Updates subscription status (e.g. active, past_due, canceled)
- customer.subscription.deleted → Marks subscription as canceled

This endpoint is the source of truth for subscription state in the system.
""",
    response_description="Webhook acknowledgment response"
)
async def stripe_webhook(request: Request):

    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    if not endpoint_secret:
        raise HTTPException(status_code=500, detail="Missing webhook secret")

   
    # VERIFY STRIPE SIGNATURE
    try:
        event = stripe.Webhook.construct_event(
            payload=payload,
            sig_header=sig_header,
            secret=endpoint_secret
        )
    except Exception as e:
        print(" Stripe signature error:", str(e))
        raise HTTPException(status_code=400, detail=str(e))


    # SAFE ACCESS (NO .get)

    event_type = event["type"]
    data = event["data"]["object"]

    print(" EVENT:", event_type)

    try:
        # CHECKOUT COMPLETED
   
        if event_type == "checkout.session.completed":

            customer_id = data["customer"]
            subscription_id = data["subscription"]

           
            # FIND USER BY STRIPE CUSTOMER ID
           
            user_resp = (
                platform_client
                .schema("platform")
                .table("users")
                .select("*")
                .eq("stripe_customer_id", customer_id)
                .execute()
            )

            user_data = user_resp.data or []

            if not user_data:
                print(" No user found for customer:", customer_id)
                return {"received": True}

            user = user_data[0]
            user_id = user["id"]

          
            # GET STRIPE SUB
           
            subscription = stripe.Subscription.retrieve(subscription_id)

            price_id = subscription["items"]["data"][0]["price"]["id"]

            plan_value = "PRO"
            if STRIPE_ELITE_PRICE_ID in price_id:
                plan_value = "ELITE"

          
            # UPDATE USER
        
            platform_client.schema("platform").table("users") \
                .update({
                    "plan": plan_value,
                    "stripe_customer_id": customer_id
                }) \
                .eq("id", user_id) \
                .execute()

            # UPSERT SUBSCRIPTION
     
            platform_client.schema("platform").table("subscriptions") \
                .upsert({
                    "user_id": user_id,
                    "plan": plan_value,
                    "status": "active",
                    "stripe_sub_id": subscription_id,
                }) \
                .execute()

            print(" UPDATED USER:", user_id, plan_value)

        elif event_type == "customer.subscription.updated":

            platform_client.schema("platform").table("subscriptions") \
                .update({
                    "status": data["status"]
                }) \
                .eq("stripe_sub_id", data["id"]) \
                .execute()

            print(" SUB UPDATED")

        elif event_type == "customer.subscription.deleted":

            platform_client.schema("platform").table("subscriptions") \
                .update({
                    "status": "canceled"
                }) \
                .eq("stripe_sub_id", data["id"]) \
                .execute()

            print(" SUB CANCELED")

    except Exception as e:
        print(" WEBHOOK ERROR:", str(e))

    return {"received": True}