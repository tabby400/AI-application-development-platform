from pydantic import BaseModel, EmailStr, Field


class SignupRequest(BaseModel):
    email: EmailStr = Field(
        ...,
        description="Email address used to create the account.",
        example="tabby@gmail.com",
    )

    password: str = Field(
        ...,
        min_length=6,
        description="Password for the new account (minimum 6 characters).",
        example="maincharacter35",
    )


class LoginRequest(BaseModel):
    email: EmailStr = Field(
        ...,
        description="Registered account email.",
        example="tabby@gmail.com",
    )

    password: str = Field(
        ...,
        min_length=6,
        description="Account password.",
        example="Password123!",
    )


class RefreshRequest(BaseModel):
    refresh_token: str = Field(
        ...,
        description="Refresh token issued during login.",
        example="eyJhbGciOiJI",
    )