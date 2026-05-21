"""Application business logic for applying, listing and stage management.

The service validates applicant/admin workflows, coordinates repository
operations and owns resume file storage path handling.
"""

from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

from src.api.core.exceptions.application_exceptions import (
    ApplicationNotFoundException,
    ApplicationStageNotFoundException,
    ApplicationValidationException,
    DuplicateApplicationException,
    ResumeNotFoundException,
)
from src.api.core.exceptions.job_exceptions import JobNotFoundException, UnauthorizedException
from src.api.data.models.postgres import ApplicationStatus, JobStatus, UserRole
from src.api.data.repositories.applicant_repository import ApplicantRepository
from src.api.data.repositories.application_repository import ApplicationRepository
from src.api.data.repositories.job_repository import JobRepository
from src.api.schemas.application_schema import ApplicationCreate


RESUME_STORAGE_DIR = Path(__file__).resolve().parents[2] / "data" / "storage" / "resumes"


class ApplicationService:
    """Coordinate application workflows between routes and repositories."""

    def __init__(self, db):
        """Store the async database session used by repository instances."""
        self.db = db

    def _ensure_applicant(self, user):
        """Raise when the current user is not an applicant."""
        if user.role != UserRole.APPLICANT:
            raise UnauthorizedException("Only applicants can access this resource")

    async def _store_resume(self, resume_file, applicant_user_id, job_id):
        """Persist an uploaded resume and return its API-relative path."""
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
        """Resolve a stored resume path while preventing access outside storage."""
        api_root = Path(__file__).resolve().parents[2]
        resume_path = (api_root / resume_url).resolve()
        storage_dir = RESUME_STORAGE_DIR.resolve()

        if not resume_path.is_file() or storage_dir not in resume_path.parents:
            raise ResumeNotFoundException()
        return resume_path

    def _ensure_job_accepts_applications(self, job):
        """Validate job visibility rules shared by apply and reapply."""
        if job.status != JobStatus.OPEN or job.is_deleted or not job.is_active:
            raise ApplicationValidationException("Job is not open for applications")
        if job.application_deadline and job.application_deadline < datetime.now(timezone.utc):
            raise ApplicationValidationException("Application deadline has passed")

    async def apply_to_job_service(self, job_id, resume_file, current_user):
        """Apply the authenticated applicant to an open job with a resume."""
        self._ensure_applicant(current_user)
        applicant_repo = ApplicantRepository(self.db)
        profile = await applicant_repo.get_profile_by_user_id(current_user.id)
        if not profile:
            raise ApplicationValidationException("Applicant profile is required before applying")

        job_repo = JobRepository(self.db)
        job = await job_repo.get_job_by_id(job_id)
        if not job:
            raise JobNotFoundException(job_id)
        self._ensure_job_accepts_applications(job)

        repo = ApplicationRepository(self.db)
        existing_application = await repo.get_application_by_job_and_user(job_id, current_user.id)
        if existing_application:
            if existing_application.current_status == ApplicationStatus.REJECTED:
                raise ApplicationValidationException("Rejected applications cannot be reapplied")
            if existing_application.is_active:
                raise DuplicateApplicationException()
            if existing_application.withdrawn_at is None:
                raise DuplicateApplicationException()
            if repo.has_scheduled_stage(existing_application):
                raise ApplicationValidationException("Applications with scheduled stages cannot be reapplied")

            resume_url = await self._store_resume(resume_file, current_user.id, job_id)
            return await repo.reapply_application(existing_application, resume_url)

        resume_url = await self._store_resume(resume_file, current_user.id, job_id)
        application_data = ApplicationCreate(job_id=job_id, resume_url=resume_url)
        application = await repo.create_application(application_data, current_user.id)
        if not application:
            resume_path = Path(__file__).resolve().parents[2] / resume_url
            if resume_path.exists():
                # Remove the uploaded file if DB creation failed after storage.
                resume_path.unlink()
            raise DuplicateApplicationException()
        return application

    async def get_my_applications_service(self, current_user):
        """Return applications belonging to the authenticated applicant."""
        self._ensure_applicant(current_user)
        repo = ApplicationRepository(self.db)
        return await repo.get_applications_by_user(current_user.id)

    async def get_my_application_service(self, application_id, current_user):
        """Return one application owned by the authenticated applicant."""
        self._ensure_applicant(current_user)
        repo = ApplicationRepository(self.db)
        application = await repo.get_application_by_id_for_user(application_id, current_user.id)
        if not application:
            raise ApplicationNotFoundException()
        return application

    async def get_applications_by_job_service(self, job_id):
        """Return all applications for an existing job."""
        job_repo = JobRepository(self.db)
        job = await job_repo.get_job_by_id(job_id)
        if not job:
            raise JobNotFoundException(job_id)
        repo = ApplicationRepository(self.db)
        return await repo.get_applications_by_job(job_id)

    async def get_application_admin_service(self, application_id):
        """Return full application details for admin views."""
        repo = ApplicationRepository(self.db)
        application = await repo.get_application_by_id(application_id)
        if not application:
            raise ApplicationNotFoundException()
        return application

    async def get_my_resume_path_service(self, application_id, current_user):
        """Return the stored resume path for the authenticated applicant."""
        application = await self.get_my_application_service(application_id, current_user)
        return self._resolve_resume_path(application.resume_url)

    async def get_resume_path_admin_service(self, application_id):
        """Return the stored resume path for an admin application lookup."""
        application = await self.get_application_admin_service(application_id)
        return self._resolve_resume_path(application.resume_url)

    async def update_application_status_service(self, application_data):
        """Update an application's current status."""
        repo = ApplicationRepository(self.db)
        application = await repo.update_application_status(application_data)
        if not application:
            raise ApplicationNotFoundException()
        return application

    async def withdraw_application_service(self, application_data, current_user):
        """Withdraw an application owned by the authenticated applicant."""
        self._ensure_applicant(current_user)
        repo = ApplicationRepository(self.db)
        application = await repo.get_application_by_id_for_user(application_data.id, current_user.id)
        if not application:
            raise ApplicationNotFoundException()
        if application.current_status == ApplicationStatus.REJECTED:
            raise ApplicationValidationException("Rejected applications cannot be withdrawn")
        if not application.is_active:
            raise ApplicationValidationException("Application is already withdrawn")
        if application.withdrawn_at is not None:
            raise ApplicationValidationException("Reapplied applications cannot be withdrawn again")
        if not application.job:
            raise JobNotFoundException(application.job_id)
        self._ensure_job_accepts_applications(application.job)
        if repo.has_scheduled_stage(application):
            raise ApplicationValidationException("Applications cannot be withdrawn after a stage is scheduled")

        withdrawn_application = await repo.withdraw_application(application_data.id, current_user.id)
        if not withdrawn_application:
            raise ApplicationNotFoundException()
        return withdrawn_application

    async def create_stage_service(self, stage_data, current_admin):
        """Create an application stage and optionally mark it current."""
        repo = ApplicationRepository(self.db)
        application = await repo.get_application_by_id(stage_data.application_id)
        if not application:
            raise ApplicationNotFoundException()

        stage = await repo.create_stage(stage_data, current_admin.id)
        if not stage:
            raise ApplicationValidationException("Stage order already exists for this application")
        if stage_data.make_current_stage:
            await repo.set_current_stage(stage.application_id, stage.id)
        return stage

    async def update_stage_service(self, stage_data, current_admin):
        """Update an application stage and optionally make it current."""
        repo = ApplicationRepository(self.db)
        stage = await repo.update_stage(stage_data, current_admin.id)
        if stage == "duplicate_stage_order":
            raise ApplicationValidationException("Stage order already exists for this application")
        if not stage:
            raise ApplicationStageNotFoundException()
        if stage_data.make_current_stage:
            await repo.set_current_stage(stage.application_id, stage.id)
        return stage
