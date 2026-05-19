from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from src.api.core.exceptions.job_exceptions import JobNotFoundException
from src.api.core.services.job_service import JobService
from src.api.schemas.job_schema import job_schema
from src.api.rest.routes.dependencies import get_db_dependency
from src.api.utils.auth_verification import get_current_user, get_current_admin_user

router = APIRouter(tags=["jobs"])

#User functions
@router.get("/jobs",response_model=list[job_schema.JobListApplicant])
async def get_jobs(
    db: AsyncSession = Depends(get_db_dependency()),
    current_user=Depends(get_current_user),
):
    service = JobService(db)
    return await service.get_all_jobs_service()

@router.get("/jobs/{job_id}",response_model=job_schema.JobGetApplicant)
async def get_job(
    job_id:int,
    db: AsyncSession = Depends(get_db_dependency()),
    current_user=Depends(get_current_user),
):
    service = JobService(db)
    job=await service.get_job_by_id_service(job_id)
    if job:
        return job
    raise JobNotFoundException(job_id)

#Admin functions
@router.get("/admin/jobs",response_model=list[job_schema.JobListAdmin])
async def get_jobs_admin(
    db: AsyncSession = Depends(get_db_dependency()),
    current_admin=Depends(get_current_admin_user),
):
    service = JobService(db)
    return await service.get_all_jobs_admin_service()

@router.post("/postjobs")
async def post_job(
    db: AsyncSession = Depends(get_db_dependency()),
    job: job_schema.JobCreate = Depends(),
    current_admin=Depends(get_current_admin_user),
):
    service = JobService(db)
    return await service.post_job_service(job,current_admin)

@router.post("/updatejobs")
async def update_job(
    db: AsyncSession = Depends(get_db_dependency()),
    job: job_schema.JobUpdate = Depends(),
    current_admin=Depends(get_current_admin_user),
):
    service=JobService(db)
    return await service.update_job_service(job)

@router.post("/publishjobs")
async def publish_job(
    db: AsyncSession = Depends(get_db_dependency()),
    job: job_schema.JobPublish = Depends(),
    current_admin=Depends(get_current_admin_user),
):
    service=JobService(db)
    return await service.publish_job_service(job)

@router.post("/closejobs")
async def close_job(
    db: AsyncSession = Depends(get_db_dependency()),
    job: job_schema.JobClose = Depends(),
    current_admin=Depends(get_current_admin_user),
):
    service=JobService(db)
    return await service.close_job_service(job)

@router.post("/softdeletejobs")
async def soft_delete_job(
    db: AsyncSession = Depends(get_db_dependency()),
    job: job_schema.JobSoftDelete = Depends(),
    current_admin=Depends(get_current_admin_user),
):
    service=JobService(db)
    return await service.soft_delete_job_service(job)


