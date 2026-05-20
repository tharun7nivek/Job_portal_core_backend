"""SQLAlchemy model for application pipeline stages."""

from sqlalchemy import Boolean, Column, Enum, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql.expression import text
from sqlalchemy.sql.sqltypes import TIMESTAMP

from src.api.data.models.postgres.common import Base, StageStatus, timestamp_column


class ApplicationStage(Base):
    """A single ordered stage in an application's hiring workflow."""

    __tablename__ = "application_stages"
    __table_args__ = (
        UniqueConstraint("application_id", "stage_order", name="uq_application_stages_order"),
    )

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    stage_order = Column(Integer, nullable=False)
    stage_name = Column(String(50), nullable=False)
    stage_status = Column(Enum(StageStatus, name="stage_status"), nullable=False)
    scheduled_at = Column(TIMESTAMP(timezone=True), nullable=True)
    completed_at = Column(TIMESTAMP(timezone=True), nullable=True)
    venue = Column(String(255), nullable=True)
    instructions = Column(Text, nullable=True)
    updated_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_active = Column(Boolean, nullable=False, server_default=text("TRUE"))
    created_at = timestamp_column(created=True)
    updated_at = timestamp_column()

    application = relationship(
        "Application",
        back_populates="stages",
        foreign_keys="ApplicationStage.application_id",
    )
    updated_by_user = relationship("User", back_populates="stage_updates")
