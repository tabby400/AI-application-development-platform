from dotenv import load_dotenv
import os

load_dotenv()

APP_NAME = os.getenv("APP_NAME", "Veyron Backend")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

SUPABASE_URL = os.getenv("SUPABASE_URL")

# this is for the frontend for the plstform use
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")

# this is for backend workers the temporal part, the engine
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

MOCK_MODE = os.getenv("MOCK_MODE", "true").lower() == "true"

# Stripe keys and product ids
# Stripe
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY")

STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")

STRIPE_PRO_PRICE_ID = os.getenv("STRIPE_PRO_PRICE_ID")

STRIPE_ELITE_PRICE_ID = os.getenv("STRIPE_ELITE_PRICE_ID")

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")

# Sentry
SENTRY_DSN = os.getenv("SENTRY_DSN")

# PostHog
POSTHOG_API_KEY = os.getenv("POSTHOG_API_KEY")
POSTHOG_HOST = os.getenv("POSTHOG_HOST")

# Backblaze B2 (Artifact Storage)
BACKBLAZE_KEY_ID = os.getenv("BACKBLAZE_KEY_ID")
BACKBLAZE_APP_KEY = os.getenv("BACKBLAZE_APP_KEY")
BACKBLAZE_BUCKET_NAME = os.getenv("BACKBLAZE_BUCKET_NAME")
BACKBLAZE_ENDPOINT = os.getenv("BACKBLAZE_ENDPOINT")

# Deployment Provider (VERY IMPORTANT)
DEPLOYMENT_PROVIDER = os.getenv("DEPLOYMENT_PROVIDER")
# Railway
RAILWAY_API_TOKEN = os.getenv("RAILWAY_API_TOKEN")

# ======================================================
# LLM CONFIG (VEYRON V1)
# ======================================================

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "mock").lower()
LLM_MODEL = os.getenv("LLM_MODEL")

# Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Claude (future use)
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# OpenAI (future use)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

#IMAGE GENERATION
IMAGE_PROVIDER = os.getenv("IMAGE_PROVIDER", "dalle").lower()

DALLE_API_KEY = os.getenv("DALLE_API_KEY")

DALLE_MODEL = os.getenv("DALLE_MODEL", "dall-e-3")

# VIDEO GENERATION
VIDEO_PROVIDER = os.getenv("VIDEO_PROVIDER", "mock").lower()
RUNWAY_API_KEY = os.getenv("RUNWAY_API_KEY")
KLING_API_KEY = os.getenv("KLING_API_KEY")
MAX_VIDEO_CLIPS = int(os.getenv("MAX_VIDEO_CLIPS", "10"))


# MEDIA UPLOAD RETENTION
UPLOAD_RETENTION_DAYS = int(os.getenv("UPLOAD_RETENTION_DAYS", "30"))