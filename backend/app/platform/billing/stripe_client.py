import stripe
from app.core.config import STRIPE_SECRET_KEY

if not STRIPE_SECRET_KEY:
    raise ValueError("STRIPE_SECRET_KEY is not set")

stripe.api_key = STRIPE_SECRET_KEY