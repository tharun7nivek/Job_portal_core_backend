from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ApplicantProfileCreate(BaseModel):
    full_name: str
    phone: str
    location: str | None = None


class ApplicantProfileUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    location: str | None = None
    is_active: bool | None = None


class ApplicantProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    full_name: str
    phone: str
    location: str | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ApplicantProfileAdmin(ApplicantProfileResponse):
    pass


class applicant_schema:
    ApplicantProfileCreate = ApplicantProfileCreate
    ApplicantProfileUpdate = ApplicantProfileUpdate
    ApplicantProfileResponse = ApplicantProfileResponse
    ApplicantProfileAdmin = ApplicantProfileAdmin
