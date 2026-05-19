from sqlalchemy import select

from src.api.data.models.postgres import ApplicantProfile


class ApplicantRepository:
    def __init__(self, db):
        self.db = db

    async def get_profile_by_user_id(self, user_id):
        result = await self.db.execute(
            select(ApplicantProfile).where(ApplicantProfile.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def create_profile(self, profile_data, user_id):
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
