import stripe

from app.core.config import (
    STRIPE_PRO_PRICE_ID,
    STRIPE_ELITE_PRICE_ID,
    FRONTEND_URL,
)

from app.platform.billing.stripe_client import stripe
from app.core.supabase import platform_client


class BillingService:

    @staticmethod
    def create_checkout_session(user_id: str, email: str, plan: str) -> str:

        if plan not in ["PRO", "ELITE"]:
            raise ValueError("Invalid plan")

        price_id = STRIPE_PRO_PRICE_ID if plan == "PRO" else STRIPE_ELITE_PRICE_ID

        # =========================
        # GET USER (SAFE)
        # =========================
        user_resp = (
            platform_client
            .schema("platform")
            .table("users")
            .select("*")
            .eq("id", user_id)
            .execute()
        )

        user_data = user_resp.data if user_resp and hasattr(user_resp, "data") else None

        if not user_data or len(user_data) == 0:
            raise Exception("User not found in platform.users")

        user = user_data[0]

        customer_id = user.get("stripe_customer_id")

        # =========================
        # CREATE STRIPE CUSTOMER
        # =========================
        if not customer_id:
            customer = stripe.Customer.create(
                email=email,
                metadata={"user_id": user_id}
            )
            customer_id = customer.id

            platform_client.schema("platform").table("users") \
                .update({"stripe_customer_id": customer_id}) \
                .eq("id", user_id) \
                .execute()

        # =========================
        # CREATE CHECKOUT SESSION
        # =========================
        session = stripe.checkout.Session.create(
            customer=customer_id,
            mode="subscription",
            payment_method_types=["card"],
            line_items=[{"price": price_id, "quantity": 1}],
            success_url=f"{FRONTEND_URL}/billing/success",
            cancel_url=f"{FRONTEND_URL}/billing/cancel",
            metadata={
                "user_id": user_id,
                "plan": plan
            },
        )

        return session.url