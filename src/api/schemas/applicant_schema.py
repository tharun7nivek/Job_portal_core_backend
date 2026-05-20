"""Schemas for applicant profile creation, update and responses.

These Pydantic models validate input for profile endpoints and
serialize DB models for responses.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ApplicantProfileCreate(BaseModel):
    """Input schema for creating an applicant profile."""

    full_name: str
    phone: str
    location: str | None = None


class ApplicantProfileUpdate(BaseModel):
    """Input schema for partial applicant profile updates."""

    full_name: str | None = None
    phone: str | None = None
    location: str | None = None
    is_active: bool | None = None


class ApplicantProfileResponse(BaseModel):
    """Response schema for applicant profile with timestamps."""
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    full_name: str
    phone: str
    location: str | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ApplicantProfileAdmin(ApplicantProfileResponse):
    """Admin view for applicant profile (same as response for now)."""
    pass


class applicant_schema:
    """Namespace wrapper preserving existing route import style."""

    ApplicantProfileCreate = ApplicantProfileCreate
    ApplicantProfileUpdate = ApplicantProfileUpdate
    ApplicantProfileResponse = ApplicantProfileResponse
    ApplicantProfileAdmin = ApplicantProfileAdmin
