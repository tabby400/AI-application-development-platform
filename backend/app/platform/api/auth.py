from fastapi import APIRouter, HTTPException, Depends, Body

from app.platform.schemas.auth import (
    SignupRequest,
    LoginRequest,
    RefreshRequest
)

from app.core.supabase import platform_client
from app.core.auth_deps import get_current_user

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# SIGNUP
@router.post(
    "/signup",
    summary="Create a new user account",
    description="""
Register a new user using email and password via Supabase Authentication.

This creates a new authenticated user in the platform system.
""",
    response_description="User creation confirmation with basic user info."
)
def signup(data: SignupRequest):
    try:
        response = supabase.auth.sign_up({
            "email": data.email,
            "password": data.password
        })

        print("\n SUPABASE SIGNUP RESPONSE:")
        print(response)

        if not response or response.user is None:
            raise HTTPException(
                status_code=400,
                detail="Signup failed"
            )

        return {
            "message": "User created",
            "user": {
                "id": response.user.id,
                "email": response.user.email
            }
        }

    except Exception as e:
        print("\n SIGNUP ERROR:")
        print(str(e))
        raise HTTPException(status_code=500, detail=str(e))


# -------------------------
# LOGIN
# -------------------------
@router.post(
    "/login",
    summary="Authenticate user",
    description="""
Authenticate a user using email and password.

Returns access and refresh tokens used for authenticated API requests.
""",
    response_description="JWT access token, refresh token, and user info."
)
def login(data: LoginRequest):
    try:
        response = supabase.auth.sign_in_with_password({
            "email": data.email,
            "password": data.password
        })

        if not response.session:
            raise HTTPException(
                status_code=401,
                detail="Invalid credentials"
            )

        return {
            "access_token": response.session.access_token,
            "refresh_token": response.session.refresh_token,
            "user": {
                "id": response.user.id,
                "email": response.user.email
            }
        }

    except Exception as e:
        print("\n LOGIN ERROR:")
        print(str(e))
        raise HTTPException(status_code=500, detail=str(e))


# -------------------------
# REFRESH TOKEN
# -------------------------
@router.post(
    "/refresh",
    summary="Refresh authentication token",
    description="""
Generate a new access token using a valid refresh token.

This is used to maintain user sessions without requiring re-login.
""",
    response_description="New access and refresh tokens."
)
def refresh(data: RefreshRequest):
    try:
        response = supabase.auth.refresh_session(
            data.refresh_token
        )

        if not response.session:
            raise HTTPException(
                status_code=401,
                detail="Invalid refresh token"
            )

        return {
            "access_token": response.session.access_token,
            "refresh_token": response.session.refresh_token
        }

    except Exception as e:
        print("\n REFRESH ERROR:")
        print(str(e))
        raise HTTPException(status_code=401, detail=str(e))


# -------------------------
# LOGOUT
# -------------------------
@router.post(
    "/logout",
    summary="Logout user",
    description="""
Logs out the current user and invalidates their session.
""",
    response_description="Logout confirmation message."
)
def logout():
    try:
        supabase.auth.sign_out()

        return {
            "message": "Logged out successfully"
        }

    except Exception as e:
        print("\n LOGOUT ERROR:")
        print(str(e))
        raise HTTPException(status_code=500, detail=str(e))


# -------------------------
# PROTECTED ROUTE
# -------------------------
@router.get(
    "/me",
    summary="Get current user",
    description="""
Returns the currently authenticated user.

Requires a valid JWT access token.
""",
    response_description="Authenticated user profile information."
)
def get_me(user=Depends(get_current_user)):
    return {
        "user_id": user.id,
        "email": user.email
    }