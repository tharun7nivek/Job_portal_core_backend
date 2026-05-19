from datetime import datetime

from pydantic import BaseModel, ConfigDict

from src.api.data.models.postgres import EmploymentType, JobStatus


class JobCreate(BaseModel):
	title: str
	department: str
	location: str
	employment_type: EmploymentType
	description: str
	status: JobStatus


class JobUpdate(BaseModel):
	id: int
	title: str | None = None
	department: str | None = None
	location: str | None = None
	employment_type: EmploymentType | None = None
	description: str | None = None
	status: JobStatus | None = None


class JobPublish(JobUpdate):
	pass


class JobClose(JobUpdate):
	pass


class JobSoftDelete(JobUpdate):
	pass


class JobListApplicant(BaseModel):
	model_config = ConfigDict(from_attributes=True)

	id: int
	title: str
	department: str
	location: str
	employment_type: EmploymentType
	status: JobStatus


class JobGetApplicant(BaseModel):
	model_config = ConfigDict(from_attributes=True)

	id: int
	title: str
	department: str
	location: str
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
	location: str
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
