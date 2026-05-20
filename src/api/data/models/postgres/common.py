from enum import Enum as PyEnum

from sqlalchemy import Column
from sqlalchemy.sql.expression import text
from sqlalchemy.sql.sqltypes import TIMESTAMP

from src.api.data.clients.postgres.database import Base


class UserRole(PyEnum):
    APPLICANT = "APPLICANT"
    ADMIN = "ADMIN"


class EmploymentType(PyEnum):
    FULL_TIME = "FULL_TIME"
    PART_TIME = "PART_TIME"
    INTERN = "INTERN"
    CONTRACT = "CONTRACT"


class WorkMode(PyEnum):
    ONSITE = "ONSITE"
    REMOTE = "REMOTE"
    HYBRID = "HYBRID"


class JobStatus(PyEnum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"


class ApplicationStatus(PyEnum):
    APPLIED = "APPLIED"
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"


class StageStatus(PyEnum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    CLEARED = "CLEARED"
    FAILED = "FAILED"


def timestamp_column(created: bool = False, **kwargs):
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
