"""SQLAlchemy model for job applications."""

from sqlalchemy import Boolean, Column, Enum, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql.expression import text
from sqlalchemy.sql.sqltypes import TIMESTAMP

from src.api.data.models.postgres.common import Base, ApplicationStatus, timestamp_column


class Application(Base):
    """Application submitted by an applicant for a specific job."""

    __tablename__ = "applications"
    __table_args__ = (
        UniqueConstraint("job_id", "applicant_user_id", name="uq_applications_job_applicant"),
    )

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    applicant_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    resume_url = Column(String(500), nullable=False)
    current_status = Column(Enum(ApplicationStatus, name="application_status"), nullable=False)
    current_stage_id = Column(Integer, ForeignKey("application_stages.id"), nullable=True)
    applied_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP"))
    withdrawn_at = Column(TIMESTAMP(timezone=True), nullable=True)
    rejected_reason = Column(Text, nullable=True)
    is_active = Column(Boolean, nullable=False, server_default=text("TRUE"))
    created_at = timestamp_column(created=True)
    updated_at = timestamp_column()

    job = relationship("Job", back_populates="applications")
    applicant_user = relationship("User", back_populates="applications")
    current_stage = relationship(
        "ApplicationStage",
        foreign_keys=[current_stage_id],
        post_update=True,
    )
    stages = relationship(
        "ApplicationStage",
        back_populates="application",
        foreign_keys="ApplicationStage.application_id",
        cascade="all, delete-orphan",
    )
