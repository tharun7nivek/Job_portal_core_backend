"""Pydantic schemas for job-related requests and responses.

These models are used by route handlers to validate incoming data and
to serialize database models into JSON responses. Use the `job_schema`
namespace at the bottom to import groups of related classes.
"""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from src.api.data.models.postgres import EmploymentType, JobStatus, WorkMode


class JobCreate(BaseModel):
	"""Input schema for creating a job posting."""

	title: str
	department: str
	branch_name: str | None = None
	city: str
	state: str
	country: str
	work_mode: WorkMode
	experience_min: int | None = None
	experience_max: int | None = None
	skills: list[str] | None = None
	salary_min: Decimal | None = None
	salary_max: Decimal | None = None
	salary_disclosed: bool = True
	no_salary: bool = False
	experience_required: bool = True
	application_deadline: datetime | None = None
	employment_type: EmploymentType
	description: str
	status: JobStatus


class JobUpdate(BaseModel):
	"""Input schema for partial job updates."""

	id: int
	title: str | None = None
	department: str | None = None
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
	salary_disclosed: bool | None = None
	no_salary: bool | None = None
	experience_required: bool | None = None
	application_deadline: datetime | None = None
	employment_type: EmploymentType | None = None
	description: str | None = None


class JobPublish(BaseModel):
	"""Input schema for publishing a job."""

	id: int


class JobClose(BaseModel):
	"""Input schema for closing a job."""

	id: int
	close_reason: str | None = None


class JobSoftDelete(BaseModel):
	"""Input schema for soft-deleting a job."""

	id: int


class JobListApplicant(BaseModel):
	"""Response schema for applicant-facing job list items.

	Uses `from_attributes=True` to allow direct conversion from SQLAlchemy
	model instances via attribute access.
	"""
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
	salary_disclosed: bool
	no_salary: bool
	experience_required: bool
	application_deadline: datetime | None = None
	employment_type: EmploymentType
	status: JobStatus


class JobGetApplicant(BaseModel):
	"""Full job details exposed to applicants."""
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
	salary_disclosed: bool
	no_salary: bool
	experience_required: bool
	application_deadline: datetime | None = None
	employment_type: EmploymentType
	description: str
	status: JobStatus
	created_at: datetime
	updated_at: datetime


class JobListAdmin(BaseModel):
	"""Detailed job schema for admin views including meta fields."""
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
	salary_disclosed: bool
	no_salary: bool
	experience_required: bool
	application_deadline: datetime | None = None
	employment_type: EmploymentType
	description: str
	status: JobStatus
	close_reason: str | None = None
	closed_at: datetime | None = None
	is_deleted: bool
	deleted_at: datetime | None = None
	created_by: int
	is_active: bool
	created_at: datetime
	updated_at: datetime


class job_schema:
	"""Namespace wrapper preserving existing route import style."""

	JobCreate = JobCreate
	JobUpdate = JobUpdate
	JobPublish = JobPublish
	JobClose = JobClose
	JobSoftDelete = JobSoftDelete
	JobListApplicant = JobListApplicant
	JobGetApplicant = JobGetApplicant
	JobListAdmin = JobListAdmin
