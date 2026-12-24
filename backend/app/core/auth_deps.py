from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
import httpx
import time

from app.core.config import SUPABASE_URL

# Authorization: Bearer (token here) is expected
security = HTTPBearer()

# jwks endpoint has the supabase public keys yess
#keys are used to verify jwt signatures
JWKS_URL = f"{SUPABASE_URL}/auth/v1/.well-known/jwks.json"

# this is the  jwt issuer
ISSUER = f"{SUPABASE_URL}/auth/v1"
# public key from supabase  r cached for an hour to avoid downloading on wevry request
_jwks_cache = None
_jwks_last_fetch = 0
JWKS_CACHE_TTL = 3600

# fetching the public keys in supabase and cached are returned if fetched in a one hour period
async def get_jwks():
    global _jwks_cache, _jwks_last_fetch

    now = time.time()

    # return cached ,,keys if still valid
    if (
        _jwks_cache is not None
        and now - _jwks_last_fetch < JWKS_CACHE_TTL
    ):
        return _jwks_cache

    async with httpx.AsyncClient(timeout=5.0) as client:
        response = await client.get(JWKS_URL)
        response.raise_for_status()

    _jwks_cache = response.json()
    _jwks_last_fetch = now

    return _jwks_cache

# the middleware to authorize and returns user object if the token is valid
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security)
):
    token = credentials.credentials

    try:
        # Get Supabase public keys
        jwks = await get_jwks()

        # Read token header
        header = jwt.get_unverified_header(token)

        kid = header.get("kid")
        alg = header.get("alg")

        if not kid:
            raise HTTPException(
                status_code=401,
                detail="Missing signing key"
            )

        # Find matching key
        signing_key = next(
            (
                key
                for key in jwks["keys"]
                if key["kid"] == kid
            ),
            None,
        )

        if not signing_key:
            raise HTTPException(
                status_code=401,
                detail="Unknown signing key"
            )

        # Verifying jwt token e.g sinature, exp, issuer, token strusture and issued at(iat)
        payload = jwt.decode(
            token,
            signing_key,
            algorithms=[alg],
            issuer=ISSUER,
            options={
                "verify_aud": False,
            },
        )
        # extracting user id 
        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="Missing user id"
            )
        
        #accessing current_user.id  current_user.role current_user.email
      
        return type(
            "User",
            (),
            {
                "id": user_id,
                "email": payload.get("email"),
                "role": payload.get("role"),
                "session_id": payload.get("session_id"),
            },
        )()

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Authentication service unavailable"
        )