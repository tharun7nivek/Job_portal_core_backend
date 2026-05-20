"""Service layer for job filtering operations.

This module provides higher-level methods consumed by route handlers
to retrieve filtered job lists for applicants and admins.
"""

from src.api.data.repositories.filter_repository import FilterRepository


class FilterService:
    """Thin service wrapper around `FilterRepository`.

    Keeps controller logic simple and makes testing/service-level
    orchestration straightforward.
    """

    def __init__(self, db):
        """Store the async database session for repository access."""
        self.db = db

    async def get_all_jobs_service(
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
        """Return visible jobs for applicants using repository filters."""
        repo = FilterRepository(self.db)
        jobs = await repo.get_visible_jobs(
            search=search,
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
        return jobs

    async def get_all_jobs_admin_service(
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
        """Return all jobs for admin view using repository filters."""
        repo = FilterRepository(self.db)
        jobs = await repo.get_all_jobs(
            search=search,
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
        return jobs
