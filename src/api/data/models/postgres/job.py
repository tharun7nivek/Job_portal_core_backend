"""SQLAlchemy model for job postings."""

from sqlalchemy import Boolean, Column, Enum, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql.expression import text
from sqlalchemy.sql.sqltypes import TIMESTAMP

from src.api.data.models.postgres.common import Base, EmploymentType, JobStatus, WorkMode, timestamp_column


class Job(Base):
    """Job posting created by an admin and shown to applicants when open."""

    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    department = Column(String(100), nullable=False)
    branch_name = Column(String(120), nullable=True)
    city = Column(String(120), nullable=True)
    state = Column(String(120), nullable=True)
    country = Column(String(120), nullable=True)
    work_mode = Column(Enum(WorkMode, name="work_mode"), nullable=True)
    experience_min = Column(Integer, nullable=True)
    experience_max = Column(Integer, nullable=True)
    skills = Column(ARRAY(String(80)), nullable=True)
    salary_min = Column(Numeric(12, 2), nullable=True)
    salary_max = Column(Numeric(12, 2), nullable=True)
    salary_disclosed = Column(Boolean, nullable=False, server_default=text("TRUE"))
    no_salary = Column(Boolean, nullable=False, server_default=text("FALSE"))
    experience_required = Column(Boolean, nullable=False, server_default=text("TRUE"))
    application_deadline = Column(TIMESTAMP(timezone=True), nullable=True)
    employment_type = Column(Enum(EmploymentType, name="employment_type"), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(Enum(JobStatus, name="job_status"), nullable=False)
    close_reason = Column(String(150), nullable=True)
    closed_at = Column(TIMESTAMP(timezone=True), nullable=True)
    is_deleted = Column(Boolean, nullable=False, server_default=text("FALSE"))
    deleted_at = Column(TIMESTAMP(timezone=True), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_active = Column(Boolean, nullable=False, server_default=text("TRUE"))
    created_at = timestamp_column(created=True)
    updated_at = timestamp_column()

    created_by_user = relationship("User", back_populates="jobs")
    applications = relationship("Application", back_populates="job")
