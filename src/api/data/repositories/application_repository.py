from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from src.api.data.models.postgres import (
    Application,
    ApplicationStage,
    ApplicationStatus,
    User,
)


class ApplicationRepository:
    def __init__(self, db):
        self.db = db

    def _attach_applicant_profile(self, application):
        if application and application.applicant_user:
            application.applicant_profile = application.applicant_user.applicant_profile
        return application

    def _sort_application_stages(self, application):
        if application and application.stages:
            application.stages.sort(key=lambda stage: stage.stage_order)
        return application

    async def get_application_by_job_and_user(self, job_id, applicant_user_id):
        result = await self.db.execute(
            select(Application).where(
                Application.job_id == job_id,
                Application.applicant_user_id == applicant_user_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_application_by_id(self, application_id):
        result = await self.db.execute(
            select(Application)
            .options(
                selectinload(Application.job),
                selectinload(Application.current_stage),
                selectinload(Application.stages),
                selectinload(Application.applicant_user).selectinload(User.applicant_profile),
            )
            .where(Application.id == application_id)
        )
        application = self._attach_applicant_profile(result.scalar_one_or_none())
        return self._sort_application_stages(application)

    async def get_application_by_id_for_user(self, application_id, applicant_user_id):
        result = await self.db.execute(
            select(Application)
            .options(
                selectinload(Application.job),
                selectinload(Application.current_stage),
                selectinload(Application.stages),
            )
            .where(
                Application.id == application_id,
                Application.applicant_user_id == applicant_user_id,
            )
        )
        return self._sort_application_stages(result.scalar_one_or_none())

    async def get_applications_by_user(self, applicant_user_id):
        result = await self.db.execute(
            select(Application)
            .options(
                selectinload(Application.job),
                selectinload(Application.current_stage),
            )
            .where(Application.applicant_user_id == applicant_user_id)
            .order_by(Application.applied_at.desc())
        )
        return result.scalars().all()

    async def get_applications_by_job(self, job_id):
        result = await self.db.execute(
            select(Application)
            .options(
                selectinload(Application.job),
                selectinload(Application.current_stage),
            )
            .where(Application.job_id == job_id)
            .order_by(Application.applied_at.desc())
        )
        return result.scalars().all()

    async def create_application(self, application_data, applicant_user_id):
        application = Application(
            job_id=application_data.job_id,
            applicant_user_id=applicant_user_id,
            resume_url=application_data.resume_url,
            current_status=ApplicationStatus.APPLIED,
        )
        self.db.add(application)
        try:
            await self.db.commit()
        except IntegrityError:
            await self.db.rollback()
            return None
        await self.db.refresh(application)
        return await self.get_application_by_id(application.id)

    async def update_application_status(self, application_data):
        application = await self.get_application_by_id(application_data.id)
        if not application:
            return None

        application.current_status = application_data.current_status
        await self.db.commit()
        await self.db.refresh(application)
        return await self.get_application_by_id(application.id)

    async def get_stage_by_id(self, stage_id):
        result = await self.db.execute(
            select(ApplicationStage).where(ApplicationStage.id == stage_id)
        )
        return result.scalar_one_or_none()

    async def create_stage(self, stage_data, updated_by):
        stage = ApplicationStage(
            application_id=stage_data.application_id,
            stage_order=stage_data.stage_order,
            stage_name=stage_data.stage_name,
            stage_status=stage_data.stage_status,
            scheduled_at=stage_data.scheduled_at,
            venue=stage_data.venue,
            instructions=stage_data.instructions,
            updated_by=updated_by,
        )
        self.db.add(stage)
        try:
            await self.db.commit()
        except IntegrityError:
            await self.db.rollback()
            return None
        await self.db.refresh(stage)
        return stage

    async def update_stage(self, stage_data, updated_by):
        stage = await self.get_stage_by_id(stage_data.id)
        if not stage:
            return None

        if stage_data.stage_order is not None:
            stage.stage_order = stage_data.stage_order
        if stage_data.stage_name is not None:
            stage.stage_name = stage_data.stage_name
        if stage_data.stage_status is not None:
            stage.stage_status = stage_data.stage_status
        if stage_data.scheduled_at is not None:
            stage.scheduled_at = stage_data.scheduled_at
        if stage_data.completed_at is not None:
            stage.completed_at = stage_data.completed_at
        if stage_data.venue is not None:
            stage.venue = stage_data.venue
        if stage_data.instructions is not None:
            stage.instructions = stage_data.instructions
        if stage_data.is_active is not None:
            stage.is_active = stage_data.is_active
        stage.updated_by = updated_by

        try:
            await self.db.commit()
        except IntegrityError:
            await self.db.rollback()
            return "duplicate_stage_order"
        await self.db.refresh(stage)
        return stage

    async def set_current_stage(self, application_id, stage_id):
        application = await self.get_application_by_id(application_id)
        if not application:
            return None

        application.current_stage_id = stage_id
        await self.db.commit()
        await self.db.refresh(application)
        return await self.get_application_by_id(application.id)
