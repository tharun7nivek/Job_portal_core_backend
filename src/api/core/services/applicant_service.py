"""Applicant business logic service.

Validates applicant role and coordinates repository operations for
profile CRUD and retrieval.
"""

from src.api.core.exceptions.application_exceptions import (
    ApplicantProfileAlreadyExistsException,
    ApplicantProfileNotFoundException,
)
from src.api.core.exceptions.job_exceptions import UnauthorizedException
from src.api.data.models.postgres import UserRole
from src.api.data.repositories.applicant_repository import ApplicantRepository


class ApplicantService:
    """High-level operations for applicant profiles used by routes."""

    def __init__(self, db):
        """Store the async database session for repository access."""
        self.db = db

    def _ensure_applicant(self, user):
        """Raise if the provided user is not an applicant."""
        if user.role != UserRole.APPLICANT:
            raise UnauthorizedException("Only applicants can access this resource")

    async def get_my_profile_service(self, current_user):
        """Return the current applicant's profile or raise if missing."""
        self._ensure_applicant(current_user)
        repo = ApplicantRepository(self.db)
        profile = await repo.get_profile_by_user_id(current_user.id)
        if not profile:
            raise ApplicantProfileNotFoundException()
        return profile

    async def create_my_profile_service(self, profile_data, current_user):
        """Create the current applicant's profile; prevent duplicates."""
        self._ensure_applicant(current_user)
        repo = ApplicantRepository(self.db)
        existing_profile = await repo.get_profile_by_user_id(current_user.id)
        if existing_profile:
            raise ApplicantProfileAlreadyExistsException()
        return await repo.create_profile(profile_data, current_user.id)

    async def update_my_profile_service(self, profile_data, current_user):
        """Update and return the applicant profile or raise if missing."""
        self._ensure_applicant(current_user)
        repo = ApplicantRepository(self.db)
        profile = await repo.update_profile(profile_data, current_user.id)
        if not profile:
            raise ApplicantProfileNotFoundException()
        return profile

    async def get_applicant_profile_service(self, applicant_user_id):
        """Admin: retrieve an applicant profile by user id or raise."""
        repo = ApplicantRepository(self.db)
        profile = await repo.get_profile_by_user_id(applicant_user_id)
        if not profile:
            raise ApplicantProfileNotFoundException()
        return profile
