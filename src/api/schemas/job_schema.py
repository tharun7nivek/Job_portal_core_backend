from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from src.api.data.models.postgres import EmploymentType, JobStatus, WorkMode


class JobCreate(BaseModel):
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
	employment_type: EmploymentType
	description: str
	status: JobStatus


class JobUpdate(BaseModel):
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
	employment_type: EmploymentType | None = None
	description: str | None = None


class JobPublish(BaseModel):
	id: int


class JobClose(BaseModel):
	id: int
	close_reason: str | None = None


class JobSoftDelete(BaseModel):
	id: int


class JobListApplicant(BaseModel):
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


class JobGetApplicant(BaseModel):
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
	description: str
	status: JobStatus
	created_at: datetime
	updated_at: datetime


class JobListAdmin(BaseModel):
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
	JobCreate = JobCreate
	JobUpdate = JobUpdate
	JobPublish = JobPublish
	JobClose = JobClose
	JobSoftDelete = JobSoftDelete
	JobListApplicant = JobListApplicant
	JobGetApplicant = JobGetApplicant
	JobListAdmin = JobListAdmin
