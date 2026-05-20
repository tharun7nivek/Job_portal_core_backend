"""Shared SQLAlchemy base, enums and timestamp column helper."""

from enum import Enum as PyEnum

from sqlalchemy import Column
from sqlalchemy.sql.expression import text
from sqlalchemy.sql.sqltypes import TIMESTAMP

from src.api.data.clients.postgres.database import Base


class UserRole(PyEnum):
    """Supported roles for authenticated users."""

    APPLICANT = "APPLICANT"
    ADMIN = "ADMIN"


class EmploymentType(PyEnum):
    """Supported employment contract types for jobs."""

    FULL_TIME = "FULL_TIME"
    PART_TIME = "PART_TIME"
    INTERN = "INTERN"
    CONTRACT = "CONTRACT"


class WorkMode(PyEnum):
    """Supported workplace modes for jobs."""

    ONSITE = "ONSITE"
    REMOTE = "REMOTE"
    HYBRID = "HYBRID"


class JobStatus(PyEnum):
    """Lifecycle states for job postings."""

    OPEN = "OPEN"
    CLOSED = "CLOSED"


class ApplicationStatus(PyEnum):
    """High-level status values for applications."""

    APPLIED = "APPLIED"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"


class StageStatus(PyEnum):
    """Status values for individual application stages."""

    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    CLEARED = "CLEARED"
    FAILED = "FAILED"


def timestamp_column(created: bool = False, **kwargs):
    """Build a timezone-aware timestamp column with database defaults."""
    kwargs.setdefault("nullable", False)
    if created:
        return Column(
            TIMESTAMP(timezone=True),
            server_default=text("CURRENT_TIMESTAMP"),
            **kwargs,
        )

    return Column(
        TIMESTAMP(timezone=True),
        server_default=text("CURRENT_TIMESTAMP"),
        onupdate=text("CURRENT_TIMESTAMP"),
        **kwargs,
    )
