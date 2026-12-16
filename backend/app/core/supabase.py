from supabase import create_client
from app.core.config import SUPABASE_URL, SUPABASE_ANON_KEY, SUPABASE_SERVICE_KEY

if not SUPABASE_URL:
    raise ValueError("Missing SUPABASE_URL")

if not SUPABASE_ANON_KEY:
    raise ValueError("Missing SUPABASE_ANON_KEY")

if not SUPABASE_SERVICE_KEY:
    raise ValueError("Missing SUPABASE_SERVICE_KEY")


# USER-FACING CLIENT (RLS ENABLED)
platform_client = create_client(
    SUPABASE_URL,
    SUPABASE_SERVICE_KEY
    
)

# ADMIN CLIENT (NO RLS)
engine_client = create_client(
    SUPABASE_URL,
    SUPABASE_SERVICE_KEY
)