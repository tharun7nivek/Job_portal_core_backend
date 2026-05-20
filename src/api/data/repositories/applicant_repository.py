"""Repository for applicant profile persistence operations."""

from sqlalchemy import select

from src.api.data.models.postgres import ApplicantProfile


class ApplicantRepository:
    """Encapsulates DB operations for applicant profiles.

    All DB access is done via the provided async session passed at
    initialization to make testing easier.
    """

    def __init__(self, db):
        """Store the async database session used by repository methods."""
        self.db = db

    async def get_profile_by_user_id(self, user_id):
        """Return the `ApplicantProfile` for `user_id` or `None` if missing."""
        result = await self.db.execute(
            select(ApplicantProfile).where(ApplicantProfile.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def create_profile(self, profile_data, user_id):
        """Create and persist an applicant profile."""
        profile = ApplicantProfile(
            user_id=user_id,
            full_name=profile_data.full_name,
            phone=profile_data.phone,
            location=profile_data.location,
        )
        self.db.add(profile)
        await self.db.commit()
        await self.db.refresh(profile)
        return profile

    async def update_profile(self, profile_data, user_id):
        """Update an existing applicant profile fields if present."""
        profile = await self.get_profile_by_user_id(user_id)
        if not profile:
            return None

        if profile_data.full_name is not None:
            profile.full_name = profile_data.full_name
        if profile_data.phone is not None:
            profile.phone = profile_data.phone
        if profile_data.location is not None:
            profile.location = profile_data.location
        if profile_data.is_active is not None:
            profile.is_active = profile_data.is_active

        await self.db.commit()
        await self.db.refresh(profile)
        return profile
