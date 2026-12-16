# M-14 — Environment Variables

Veyron uses environment variables for application configuration, database
connections, external APIs, storage, deployment, LLMs, image generation,
video generation, and observability.

## Application

- `APP_NAME` — Veyron backend application name.
- `ENVIRONMENT` — Current runtime environment.
- `FRONTEND_URL` — Frontend application URL.
- `MOCK_MODE` — Enables mock providers for development and testing.

## Database and Infrastructure

- `SUPABASE_URL` — Supabase project URL.
- `SUPABASE_ANON_KEY` — Supabase anonymous key.
- `SUPABASE_SERVICE_KEY` — Supabase service key used by backend workers.
- `REDIS_URL` — Redis connection URL.

## Stripe

- `STRIPE_SECRET_KEY` — Stripe secret API key.
- `STRIPE_WEBHOOK_SECRET` — Stripe webhook signing secret.
- `STRIPE_PRO_PRICE_ID` — Stripe Pro subscription price ID.
- `STRIPE_ELITE_PRICE_ID` — Stripe Elite subscription price ID.

## Observability

- `SENTRY_DSN` — Sentry error-monitoring DSN.
- `POSTHOG_API_KEY` — PostHog API key.
- `POSTHOG_HOST` — PostHog API host.

## Backblaze B2

- `BACKBLAZE_KEY_ID` — Backblaze B2 key ID.
- `BACKBLAZE_APP_KEY` — Backblaze B2 application key.
- `BACKBLAZE_BUCKET_NAME` — B2 storage bucket name.
- `BACKBLAZE_ENDPOINT` — Backblaze B2 endpoint.

## Deployment

- `DEPLOYMENT_PROVIDER` — Deployment provider used by Veyron.
- `RAILWAY_API_TOKEN` — Railway deployment API token.

## LLM

- `LLM_PROVIDER` — LLM provider selected by Veyron.
- `LLM_MODEL` — Model used by the selected LLM provider.
- `GEMINI_API_KEY` — Gemini API key.
- `ANTHROPIC_API_KEY` — Anthropic API key.
- `OPENAI_API_KEY` — OpenAI API key.

## Image Generation

- `IMAGE_PROVIDER` — Image generation provider.
- `DALLE_API_KEY` — DALL-E API key.
- `DALLE_MODEL` — DALL-E model used for image generation.

## Video Generation

- `VIDEO_PROVIDER` — Video generation provider.
- `RUNWAY_API_KEY` — Runway API key.
- `KLING_API_KEY` — Kling API key.
- `MAX_VIDEO_CLIPS` — Maximum number of video clips generated per build.

## Media

- `UPLOAD_RETENTION_DAYS` — Number of days uploaded media is retained.

## Security

Secret values must never be committed to the repository.

The real `.env` file contains private credentials and must remain private.
The `.env.example` file contains only safe placeholder values.