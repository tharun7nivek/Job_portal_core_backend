from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from src.api.data.models.postgres import (
    ApplicationStatus,
    EmploymentType,
    JobStatus,
    StageStatus,
    WorkMode,
)


class ApplicationCreate(BaseModel):
    job_id: int
    resume_url: str


class ApplicationStatusUpdate(BaseModel):
    id: int
    current_status: ApplicationStatus


class ApplicationStageCreate(BaseModel):
    application_id: int
    stage_order: int
    stage_name: str
    stage_status: StageStatus = StageStatus.PENDING
    scheduled_at: datetime | None = None
    venue: str | None = None
    instructions: str | None = None


class ApplicationStageUpdate(BaseModel):
    id: int
    stage_order: int | None = None
    stage_name: str | None = None
    stage_status: StageStatus | None = None
    scheduled_at: datetime | None = None
    completed_at: datetime | None = None
    venue: str | None = None
    instructions: str | None = None
    is_active: bool | None = None
    make_current_stage: bool = False


class JobApplicationSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    department: str
    branch_name: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    work_mode: WorkMode | None = None
    experience_min: int | None = None
    experience_max: int | None = None
    skills: list[str] | None = None
    salary_min: Decimal | None = None
    salary_max: Decimal | None = None
    employment_type: EmploymentType
    status: JobStatus
    close_reason: str | None = None
    closed_at: datetime | None = None


class ApplicantSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    full_name: str
    phone: str
    location: str | None = None


class ApplicationStageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    stage_order: int
    stage_name: str
    stage_status: StageStatus
    scheduled_at: datetime | None = None
    completed_at: datetime | None = None
    venue: str | None = None
    instructions: str | None = None
    updated_by: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ApplicationListApplicant(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int
    resume_url: str
    current_status: ApplicationStatus
    current_stage_id: int | None = None
    applied_at: datetime
    is_active: bool
    created_at: datetime
    updated_at: datetime
    job: JobApplicationSummary | None = None
    current_stage: ApplicationStageResponse | None = None


class ApplicationDetailApplicant(ApplicationListApplicant):
    stages: list[ApplicationStageResponse] = Field(default_factory=list)


class ApplicationListAdmin(ApplicationListApplicant):
    applicant_user_id: int


class ApplicationDetailAdmin(ApplicationDetailApplicant):
    applicant_user_id: int
    applicant_profile: ApplicantSummary | None = None


class application_schema:
    ApplicationCreate = ApplicationCreate
    ApplicationStatusUpdate = ApplicationStatusUpdate
    ApplicationStageCreate = ApplicationStageCreate
    ApplicationStageUpdate = ApplicationStageUpdate
    ApplicationStageResponse = ApplicationStageResponse
    ApplicationListApplicant = ApplicationListApplicant
    ApplicationDetailApplicant = ApplicationDetailApplicant
    ApplicationListAdmin = ApplicationListAdmin
    ApplicationDetailAdmin = ApplicationDetailAdmin
