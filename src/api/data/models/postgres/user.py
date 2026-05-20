"""SQLAlchemy model for platform users."""

from sqlalchemy import Boolean, Column, Enum, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql.expression import text

from src.api.data.models.postgres.common import Base, UserRole, timestamp_column


class User(Base):
    """User account with role, credentials and related job/application data."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    role = Column(Enum(UserRole, name="user_role"), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, nullable=False, server_default=text("TRUE"))
    created_at = timestamp_column(created=True)
    updated_at = timestamp_column()

    applicant_profile = relationship(
        "ApplicantProfile",
        uselist=False,
        back_populates="user",
        cascade="all, delete-orphan",
    )
    jobs = relationship("Job", back_populates="created_by_user")
    applications = relationship(
        "Application",
        foreign_keys="Application.applicant_user_id",
        back_populates="applicant_user",
    )
    stage_updates = relationship(
        "ApplicationStage",
        foreign_keys="ApplicationStage.updated_by",
        back_populates="updated_by_user",
    )
