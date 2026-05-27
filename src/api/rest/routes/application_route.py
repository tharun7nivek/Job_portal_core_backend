"""Application endpoints for applicants and admin management.

Applicant endpoints allow applying to jobs, listing and retrieving
applications and downloading stored resumes. Admin endpoints provide
controls for viewing and managing applications and stages.
"""

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.core.services.application_service import ApplicationService
from src.api.rest.routes.dependencies import get_db_dependency
from src.api.schemas.application_schema import application_schema
from src.api.utils.auth_verification import get_current_admin_user, get_current_user

router = APIRouter(tags=["applications"])


@router.post("/applications", response_model=application_schema.ApplicationDetailApplicant)
async def apply_to_job(
    job_id: int = Form(...),
    resume: UploadFile = File(...),
    db: AsyncSession = Depends(get_db_dependency()),
    current_user=Depends(get_current_user),
):
    """Apply to a job with a resume upload (applicant only)."""
    service = ApplicationService(db)
    return await service.apply_to_job_service(job_id, resume, current_user)


@router.get("/applications", response_model=list[application_schema.ApplicationListApplicant])
async def get_my_applications(
    db: AsyncSession = Depends(get_db_dependency()),
    current_user=Depends(get_current_user),
):
    """List applications for the authenticated applicant."""
    service = ApplicationService(db)
    return await service.get_my_applications_service(current_user)


@router.get(
    "/applications/{application_id}",
    response_model=application_schema.ApplicationDetailApplicant,
)
async def get_my_application(
    application_id: int,
    db: AsyncSession = Depends(get_db_dependency()),
    current_user=Depends(get_current_user),
):
    """Retrieve a single application belonging to the authenticated user."""
    service = ApplicationService(db)
    return await service.get_my_application_service(application_id, current_user)


@router.get("/applications/{application_id}/resume")
async def download_my_resume(
    application_id: int,
    db: AsyncSession = Depends(get_db_dependency()),
    current_user=Depends(get_current_user),
):
    """Download the stored resume for the applicant's application."""
    service = ApplicationService(db)
    resume_path = await service.get_my_resume_path_service(application_id, current_user)
    return FileResponse(
        resume_path,
        media_type="application/octet-stream",
        filename=resume_path.name,
    )


@router.post(
    "/applications/withdraw",
    response_model=application_schema.ApplicationDetailApplicant,
)
async def withdraw_application(
    application: application_schema.ApplicationWithdraw,
    db: AsyncSession = Depends(get_db_dependency()),
    current_user=Depends(get_current_user),
):
    """Withdraw an application owned by the authenticated user."""
    service = ApplicationService(db)
    return await service.withdraw_application_service(application, current_user)


@router.get(
    "/admin/jobs/{job_id}/applications",
    response_model=list[application_schema.ApplicationListAdmin],
)
async def get_applications_by_job_admin(
    job_id: int,
    db: AsyncSession = Depends(get_db_dependency()),
    current_admin=Depends(get_current_admin_user),
):
    """Admin: list applications for a particular job."""
    service = ApplicationService(db)
    return await service.get_applications_by_job_service(job_id)


@router.get(
    "/admin/applications/{application_id}",
    response_model=application_schema.ApplicationDetailAdmin,
)
async def get_application_admin(
    application_id: int,
    db: AsyncSession = Depends(get_db_dependency()),
    current_admin=Depends(get_current_admin_user),
):
    """Admin: retrieve full application details."""
    service = ApplicationService(db)
    return await service.get_application_admin_service(application_id)


@router.get("/admin/applications/{application_id}/resume")
async def download_application_resume_admin(
    application_id: int,
    db: AsyncSession = Depends(get_db_dependency()),
    current_admin=Depends(get_current_admin_user),
):
    """Admin: download an application's resume file."""
    service = ApplicationService(db)
    resume_path = await service.get_resume_path_admin_service(application_id)
    return FileResponse(
        resume_path,
        media_type="application/octet-stream",
        filename=resume_path.name,
    )


@router.post(
    "/admin/applications/status",
    response_model=application_schema.ApplicationDetailAdmin,
)
async def update_application_status_admin(
    application: application_schema.ApplicationStatusUpdate,
    db: AsyncSession = Depends(get_db_dependency()),
    current_admin=Depends(get_current_admin_user),
):
    """Admin: update the current status of an application."""
    service = ApplicationService(db)
    return await service.update_application_status_service(application)


@router.post(
    "/admin/applications/stages",
    response_model=application_schema.ApplicationStageResponse,
)
async def create_application_stage_admin(
    stage: application_schema.ApplicationStageCreate,
    db: AsyncSession = Depends(get_db_dependency()),
    current_admin=Depends(get_current_admin_user),
):
    """Admin: create a new stage for an application."""
    service = ApplicationService(db)
    return await service.create_stage_service(stage, current_admin)


@router.post(
    "/admin/applications/stages/update",
    response_model=application_schema.ApplicationStageResponse,
)
async def update_application_stage_admin(
    stage: application_schema.ApplicationStageUpdate,
    db: AsyncSession = Depends(get_db_dependency()),
    current_admin=Depends(get_current_admin_user),
):
    """Admin: update an existing application stage."""
    service = ApplicationService(db)
    return await service.update_stage_service(stage, current_admin)
