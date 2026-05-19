from src.api.core.exceptions.application_exceptions import (
    ApplicantProfileAlreadyExistsException,
    ApplicantProfileNotFoundException,
)
from src.api.core.exceptions.job_exceptions import UnauthorizedException
from src.api.data.models.postgres import UserRole
from src.api.data.repositories.applicant_repository import ApplicantRepository


class ApplicantService:
    def __init__(self, db):
        self.db = db

    def _ensure_applicant(self, user):
        if user.role != UserRole.APPLICANT:
            raise UnauthorizedException("Only applicants can access this resource")

    async def get_my_profile_service(self, current_user):
        self._ensure_applicant(current_user)
        repo = ApplicantRepository(self.db)
        profile = await repo.get_profile_by_user_id(current_user.id)
        if not profile:
            raise ApplicantProfileNotFoundException()
        return profile

    async def create_my_profile_service(self, profile_data, current_user):
        self._ensure_applicant(current_user)
        repo = ApplicantRepository(self.db)
        existing_profile = await repo.get_profile_by_user_id(current_user.id)
        if existing_profile:
            raise ApplicantProfileAlreadyExistsException()
        return await repo.create_profile(profile_data, current_user.id)

    async def update_my_profile_service(self, profile_data, current_user):
        self._ensure_applicant(current_user)
        repo = ApplicantRepository(self.db)
        profile = await repo.update_profile(profile_data, current_user.id)
        if not profile:
            raise ApplicantProfileNotFoundException()
        return profile

    async def get_applicant_profile_service(self, applicant_user_id):
        repo = ApplicantRepository(self.db)
        profile = await repo.get_profile_by_user_id(applicant_user_id)
        if not profile:
            raise ApplicantProfileNotFoundException()
        return profile
