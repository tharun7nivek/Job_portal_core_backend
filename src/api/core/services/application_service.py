from pathlib import Path
from uuid import uuid4

from src.api.core.exceptions.application_exceptions import (
    ApplicationNotFoundException,
    ApplicationStageNotFoundException,
    ApplicationValidationException,
    DuplicateApplicationException,
    ResumeNotFoundException,
)
from src.api.core.exceptions.job_exceptions import JobNotFoundException, UnauthorizedException
from src.api.data.models.postgres import JobStatus, UserRole
from src.api.data.repositories.applicant_repository import ApplicantRepository
from src.api.data.repositories.application_repository import ApplicationRepository
from src.api.data.repositories.job_repository import JobRepository
from src.api.schemas.application_schema import ApplicationCreate


RESUME_STORAGE_DIR = Path(__file__).resolve().parents[2] / "data" / "storage" / "resumes"


class ApplicationService:
    def __init__(self, db):
        self.db = db

    def _ensure_applicant(self, user):
        if user.role != UserRole.APPLICANT:
            raise UnauthorizedException("Only applicants can access this resource")

    async def _store_resume(self, resume_file, applicant_user_id, job_id):
        resume_content = await resume_file.read()
        if not resume_content:
            raise ApplicationValidationException("Resume file is required")

        file_suffix = Path(resume_file.filename or "").suffix
        file_name = f"user_{applicant_user_id}_job_{job_id}_{uuid4().hex}{file_suffix}"
        RESUME_STORAGE_DIR.mkdir(parents=True, exist_ok=True)

        resume_path = RESUME_STORAGE_DIR / file_name
        resume_path.write_bytes(resume_content)
        return str(resume_path.relative_to(Path(__file__).resolve().parents[2]))

    def _resolve_resume_path(self, resume_url):
        api_root = Path(__file__).resolve().parents[2]
        resume_path = (api_root / resume_url).resolve()
        storage_dir = RESUME_STORAGE_DIR.resolve()

        if not resume_path.is_file() or storage_dir not in resume_path.parents:
            raise ResumeNotFoundException()
        return resume_path

    async def apply_to_job_service(self, job_id, resume_file, current_user):
        self._ensure_applicant(current_user)
        applicant_repo = ApplicantRepository(self.db)
        profile = await applicant_repo.get_profile_by_user_id(current_user.id)
        if not profile:
            raise ApplicationValidationException("Applicant profile is required before applying")

        job_repo = JobRepository(self.db)
        job = await job_repo.get_job_by_id(job_id)
        if not job:
            raise JobNotFoundException(job_id)
        if job.status != JobStatus.OPEN or job.is_deleted or not job.is_active:
            raise ApplicationValidationException("Job is not open for applications")

        repo = ApplicationRepository(self.db)
        existing_application = await repo.get_application_by_job_and_user(job_id, current_user.id)
        if existing_application:
            raise DuplicateApplicationException()

        resume_url = await self._store_resume(resume_file, current_user.id, job_id)
        application_data = ApplicationCreate(job_id=job_id, resume_url=resume_url)
        application = await repo.create_application(application_data, current_user.id)
        if not application:
            resume_path = Path(__file__).resolve().parents[2] / resume_url
            if resume_path.exists():
                resume_path.unlink()
            raise DuplicateApplicationException()
        return application

    async def get_my_applications_service(self, current_user):
        self._ensure_applicant(current_user)
        repo = ApplicationRepository(self.db)
        return await repo.get_applications_by_user(current_user.id)

    async def get_my_application_service(self, application_id, current_user):
        self._ensure_applicant(current_user)
        repo = ApplicationRepository(self.db)
        application = await repo.get_application_by_id_for_user(application_id, current_user.id)
        if not application:
            raise ApplicationNotFoundException()
        return application

    async def get_applications_by_job_service(self, job_id):
        job_repo = JobRepository(self.db)
        job = await job_repo.get_job_by_id(job_id)
        if not job:
            raise JobNotFoundException(job_id)
        repo = ApplicationRepository(self.db)
        return await repo.get_applications_by_job(job_id)

    async def get_application_admin_service(self, application_id):
        repo = ApplicationRepository(self.db)
        application = await repo.get_application_by_id(application_id)
        if not application:
            raise ApplicationNotFoundException()
        return application

    async def get_my_resume_path_service(self, application_id, current_user):
        application = await self.get_my_application_service(application_id, current_user)
        return self._resolve_resume_path(application.resume_url)

    async def get_resume_path_admin_service(self, application_id):
        application = await self.get_application_admin_service(application_id)
        return self._resolve_resume_path(application.resume_url)

    async def update_application_status_service(self, application_data):
        repo = ApplicationRepository(self.db)
        application = await repo.update_application_status(application_data)
        if not application:
            raise ApplicationNotFoundException()
        return application

    async def create_stage_service(self, stage_data, current_admin):
        repo = ApplicationRepository(self.db)
        application = await repo.get_application_by_id(stage_data.application_id)
        if not application:
            raise ApplicationNotFoundException()

        stage = await repo.create_stage(stage_data, current_admin.id)
        if not stage:
            raise ApplicationValidationException("Stage order already exists for this application")
        await repo.set_current_stage(stage.application_id, stage.id)
        return stage

    async def update_stage_service(self, stage_data, current_admin):
        repo = ApplicationRepository(self.db)
        stage = await repo.update_stage(stage_data, current_admin.id)
        if stage == "duplicate_stage_order":
            raise ApplicationValidationException("Stage order already exists for this application")
        if not stage:
            raise ApplicationStageNotFoundException()
        if stage_data.make_current_stage:
            await repo.set_current_stage(stage.application_id, stage.id)
        return stage
