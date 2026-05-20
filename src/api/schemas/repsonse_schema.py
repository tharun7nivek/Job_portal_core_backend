"""Common response/request schemas used across the API.

Includes token shapes and simple authentication request models.
"""

from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class TokenData(BaseModel):
    """Decoded token payload containing the authenticated user id."""

    id: Optional[int] = None


class Token(BaseModel):
    """Bearer token response schema."""

    access_token: str
    token_type: str


class SignupRequest(BaseModel):
    """Signup request payload."""

    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    """Login request payload."""

    email: EmailStr
    password: str
