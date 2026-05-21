"""Repository for job filtering queries.

This module centralises search and filtering logic for Job records so
that route and service layers stay thin. It exposes methods to fetch
all jobs (admin view) and visible jobs (applicant view).
"""

from datetime import datetime, timezone

from sqlalchemy import func, or_, select

from src.api.data.models.postgres import Job, JobStatus


class FilterRepository:
    """Encapsulates database queries related to job filtering.

    Args:
        db: Async SQLAlchemy session/connection used to execute queries.
    """

    def __init__(self, db):
        """Store the async database session used by filtering queries."""
        self.db = db

    def _apply_search(self, statement, search):
        """Apply a free-text search filter to a SQLAlchemy statement.

        The search is applied across multiple text fields and the skills
        array (flattened to a string) using ILIKE for case-insensitive
        matching.
        """
        if not search:
            return statement

        search_term = f"%{search.strip()}%"
        if search_term == "%%":
            return statement

        return statement.where(
            or_(
                Job.title.ilike(search_term),
                Job.department.ilike(search_term),
                Job.description.ilike(search_term),
                Job.branch_name.ilike(search_term),
                Job.city.ilike(search_term),
                Job.state.ilike(search_term),
                Job.country.ilike(search_term),
                func.array_to_string(Job.skills, " ").ilike(search_term),
            )
        )

    def _apply_filters(
        self,
        statement,
        city=None,
        state=None,
        country=None,
        branch_name=None,
        work_mode=None,
        employment_type=None,
        department=None,
        skill=None,
        experience=None,
        min_experience=None,
        max_experience=None,
        min_salary=None,
        max_salary=None,
    ):
        """Apply all supported filter parameters to a SQLAlchemy statement.

        Supports simple text matching (ILIKE), exact enums and numeric
        ranges for experience and salary.
        """

        if city:
            statement = statement.where(Job.city.ilike(f"%{city.strip()}%"))
        if state:
            statement = statement.where(Job.state.ilike(f"%{state.strip()}%"))
        if country:
            statement = statement.where(Job.country.ilike(f"%{country.strip()}%"))
        if branch_name:
            statement = statement.where(Job.branch_name.ilike(f"%{branch_name.strip()}%"))
        if work_mode:
            statement = statement.where(Job.work_mode == work_mode)
        if employment_type:
            statement = statement.where(Job.employment_type == employment_type)
        if department:
            statement = statement.where(Job.department.ilike(f"%{department.strip()}%"))
        if skill:
            statement = statement.where(func.array_to_string(Job.skills, " ").ilike(f"%{skill.strip()}%"))

        # Applicant-facing: exact experience value
        if experience is not None:
            statement = statement.where(
                or_(
                    Job.experience_required.is_(False),
                    (
                        (Job.experience_min <= experience)
                        & (Job.experience_max >= experience)
                    ),
                )
            )

        # Range-style filters
        if min_experience is not None:
            # show jobs where job.experience_max >= min_experience
            statement = statement.where(Job.experience_max >= min_experience)
        if max_experience is not None:
            # show jobs where job.experience_min <= max_experience
            statement = statement.where(Job.experience_min <= max_experience)

        if min_salary is not None:
            # jobs paying at least min_salary (job.salary_max >= min_salary)
            statement = statement.where(
                Job.salary_disclosed.is_(True),
                Job.no_salary.is_(False),
                Job.salary_max >= min_salary,
            )
        if max_salary is not None:
            # jobs with salary_min <= max_salary
            statement = statement.where(
                Job.salary_disclosed.is_(True),
                Job.no_salary.is_(False),
                Job.salary_min <= max_salary,
            )

        return statement

    async def get_all_jobs(
        self,
        search=None,
        city=None,
        state=None,
        country=None,
        branch_name=None,
        work_mode=None,
        employment_type=None,
        department=None,
        skill=None,
        min_experience=None,
        max_experience=None,
        min_salary=None,
        max_salary=None,
    ):
        """Return all jobs (admin view) matching the provided filters.

        This method does not restrict by visibility flags.
        """

        statement = self._apply_search(select(Job), search)
        statement = self._apply_filters(
            statement,
            city=city,
            state=state,
            country=country,
            branch_name=branch_name,
            work_mode=work_mode,
            employment_type=employment_type,
            department=department,
            skill=skill,
            min_experience=min_experience,
            max_experience=max_experience,
            min_salary=min_salary,
            max_salary=max_salary,
        )
        result = await self.db.execute(statement)
        return result.scalars().all()

    async def get_visible_jobs(
        self,
        search=None,
        city=None,
        state=None,
        country=None,
        branch_name=None,
        work_mode=None,
        employment_type=None,
        department=None,
        skill=None,
        experience=None,
        min_experience=None,
        max_experience=None,
        min_salary=None,
        max_salary=None,
    ):
        """Return visible jobs (applicant view) matching filters.

        This applies the standard visibility constraints: open status,
        not deleted and active.
        """

        statement = self._apply_search(
            select(Job).where(
                Job.status == JobStatus.OPEN,
                Job.is_deleted.is_(False),
                Job.is_active.is_(True),
                or_(Job.application_deadline.is_(None), Job.application_deadline >= datetime.now(timezone.utc)),
            ),
            search,
        )
        statement = self._apply_filters(
            statement,
            city=city,
            state=state,
            country=country,
            branch_name=branch_name,
            work_mode=work_mode,
            employment_type=employment_type,
            department=department,
            skill=skill,
            experience=experience,
            min_experience=min_experience,
            max_experience=max_experience,
            min_salary=min_salary,
            max_salary=max_salary,
        )
        result = await self.db.execute(statement)
        return result.scalars().all()
