"""HTTP routes for job filtering endpoints.

These endpoints delegate to `FilterService` which in turn uses
`FilterRepository` to run the DB queries.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.core.services.filter_service import FilterService
from src.api.schemas.job_schema import job_schema
from src.api.rest.routes.dependencies import get_db_dependency
from src.api.utils.auth_verification import get_current_user, get_current_admin_user

router = APIRouter(tags=["jobs-filter"])


# User filter functions
@router.get("/jobs", response_model=list[job_schema.JobListApplicant])
async def get_jobs(
    search: str | None = None,
    city: str | None = None,
    state: str | None = None,
    country: str | None = None,
    branch_name: str | None = None,
    work_mode: str | None = None,
    employment_type: str | None = None,
    department: str | None = None,
    skill: str | None = None,
    experience: int | None = None,
    min_experience: int | None = None,
    max_experience: int | None = None,
    min_salary: int | None = None,
    max_salary: int | None = None,
    db: AsyncSession = Depends(get_db_dependency()),
    current_user=Depends(get_current_user),
):
    """Return visible jobs matching the provided filters for applicants."""
    service = FilterService(db)
    return await service.get_all_jobs_service(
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


# Admin filter functions
@router.get("/admin/jobs", response_model=list[job_schema.JobListAdmin])
async def get_jobs_admin(
    search: str | None = None,
    city: str | None = None,
    state: str | None = None,
    country: str | None = None,
    branch_name: str | None = None,
    work_mode: str | None = None,
    employment_type: str | None = None,
    department: str | None = None,
    skill: str | None = None,
    min_experience: int | None = None,
    max_experience: int | None = None,
    min_salary: int | None = None,
    max_salary: int | None = None,
    db: AsyncSession = Depends(get_db_dependency()),
    current_admin=Depends(get_current_admin_user),
):
    """Return jobs for admin view matching the provided filters."""
    service = FilterService(db)
    return await service.get_all_jobs_admin_service(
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
