"""Repository handling application records and stages.

Provides methods to create and query `Application` and
`ApplicationStage` objects. Internal helpers attach related
applicant profile data and ensure stage lists are returned in order.
"""

from datetime import datetime, timezone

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
    """Database access for application entities and stages."""

    def __init__(self, db):
        """Store the async database session used by repository methods."""
        self.db = db

    def _attach_applicant_profile(self, application):
        """Attach a related `applicant_profile` attribute when loaded via joins."""
        if application and application.applicant_user:
            application.applicant_profile = application.applicant_user.applicant_profile
        return application

    def _sort_application_stages(self, application):
        """Ensure `application.stages` is sorted by `stage_order` before returning."""
        if application and application.stages:
            application.stages.sort(key=lambda stage: stage.stage_order)
        return application

    async def get_application_by_job_and_user(self, job_id, applicant_user_id):
        """Return an application for (job_id, applicant_user_id) pair or `None`."""
        result = await self.db.execute(
            select(Application)
            .options(
                selectinload(Application.job),
                selectinload(Application.stages),
            )
            .where(
                Application.job_id == job_id,
                Application.applicant_user_id == applicant_user_id,
            )
        )
        return self._sort_application_stages(result.scalar_one_or_none())

    async def get_application_by_id(self, application_id):
        """Load an application with related job, current stage and stages.

        Also attaches applicant profile data when available and sorts stages.
        """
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
        """Return an application ensuring it belongs to the given user id."""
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
        """Return a list of applications for a user, newest first."""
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
        """Return a list of applications for a job, newest first."""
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
        """Create an application record and return the fully loaded instance.

        Handles unique constraint failures by returning `None` so callers
        can interpret duplicates.
        """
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
        """Update the status of an application and return the updated instance."""
        application = await self.get_application_by_id(application_data.id)
        if not application:
            return None

        application.current_status = application_data.current_status
        if application_data.current_status == ApplicationStatus.REJECTED:
            application.rejected_reason = application_data.rejected_reason
        else:
            application.rejected_reason = None
        await self.db.commit()
        await self.db.refresh(application)
        return await self.get_application_by_id(application.id)

    async def reapply_application(self, application, resume_url):
        """Reactivate a withdrawn application with a new resume."""
        application.resume_url = resume_url
        application.current_status = ApplicationStatus.APPLIED
        application.is_active = True
        application.rejected_reason = None
        await self.db.commit()
        await self.db.refresh(application)
        return await self.get_application_by_id(application.id)

    async def withdraw_application(self, application_id, applicant_user_id):
        """Mark an applicant-owned application as withdrawn."""
        application = await self.get_application_by_id_for_user(application_id, applicant_user_id)
        if not application:
            return None

        application.withdrawn_at = datetime.now(timezone.utc)
        application.is_active = False
        await self.db.commit()
        await self.db.refresh(application)
        return await self.get_application_by_id_for_user(application.id, applicant_user_id)

    def has_scheduled_stage(self, application):
        """Return True when any stage has been scheduled for an application."""
        return bool(application and any(stage.scheduled_at is not None for stage in application.stages))

    async def get_stage_by_id(self, stage_id):
        """Return an `ApplicationStage` by id or `None`."""
        result = await self.db.execute(
            select(ApplicationStage).where(ApplicationStage.id == stage_id)
        )
        return result.scalar_one_or_none()

    async def create_stage(self, stage_data, updated_by):
        """Create a new stage for an application.

        Returns `None` when a unique constraint (duplicate order) is hit.
        """
        stage = ApplicationStage(
            application_id=stage_data.application_id,
            stage_order=stage_data.stage_order,
            stage_name=stage_data.stage_name,
            stage_status=stage_data.stage_status,
            scheduled_at=stage_data.scheduled_at,
            venue=stage_data.venue,
            instructions=stage_data.instructions,
            updated_by=updated_by,
            is_active=stage_data.is_active,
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
        """Update an application's stage and return it, or code for duplicates."""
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
        """Mark the provided `stage_id` as the current stage for an application."""
        application = await self.get_application_by_id(application_id)
        if not application:
            return None

        application.current_stage_id = stage_id
        await self.db.commit()
        await self.db.refresh(application)
        return await self.get_application_by_id(application.id)
