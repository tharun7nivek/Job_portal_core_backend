"""SQLAlchemy model for applicant profile details."""

from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql.expression import text

from src.api.data.models.postgres.common import Base, timestamp_column


class ApplicantProfile(Base):
    """Profile details attached one-to-one to an applicant user."""

    __tablename__ = "applicant_profiles"

    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    full_name = Column(String(150), nullable=False)
    phone = Column(String(20), nullable=False)
    location = Column(String(120), nullable=True)
    is_active = Column(Boolean, nullable=False, server_default=text("TRUE"))
    created_at = timestamp_column(created=True)
    updated_at = timestamp_column()

    user = relationship("User", back_populates="applicant_profile")
