from sqlalchemy import Boolean, Column, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql.expression import text
from sqlalchemy.sql.sqltypes import TIMESTAMP

from src.api.data.models.postgres.common import Base, EmploymentType, JobStatus, timestamp_column


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    department = Column(String(100), nullable=False)
    location = Column(String(120), nullable=False)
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