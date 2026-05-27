"""Repository for core job CRUD operations.

This module contains create, read and state-change operations for
`Job` objects. Filtering/searching logic has been moved to
`filter_repository.py`.
"""

from datetime import datetime, timezone

from sqlalchemy import or_, select

from src.api.data.models.postgres import Job, JobStatus


class JobRepository:
    """Handles database-level job creation and lifecycle operations.

    Args:
        db: Async SQLAlchemy session/connection used to execute queries.
    """

    def __init__(self, db):
        """Store the async database session used by repository methods."""
        self.db = db
    
    async def post_job(self, job_data, created_by):
        """Create and persist a new `Job` record.

        Returns the created `Job` instance after commit and refresh.
        """
        new_job = Job(
            title=job_data.title,
            department=job_data.department,
            branch_name=job_data.branch_name,
            city=job_data.city,
            state=job_data.state,
            country=job_data.country,
            work_mode=job_data.work_mode,
            experience_min=job_data.experience_min,
            experience_max=job_data.experience_max,
            skills=job_data.skills,
            salary_min=job_data.salary_min,
            salary_max=job_data.salary_max,
            salary_disclosed=job_data.salary_disclosed,
            no_salary=job_data.no_salary,
            experience_required=job_data.experience_required,
            application_deadline=job_data.application_deadline,
            employment_type=job_data.employment_type,
            description=job_data.description,
            status=job_data.status,
            created_by=created_by,
        )
        self.db.add(new_job)
        await self.db.commit()
        await self.db.refresh(new_job)
        return new_job
    
    async def get_job_by_id(self, job_id):
        """Return a `Job` by its primary key, or `None` if not found."""
        result = await self.db.execute(select(Job).where(Job.id == job_id))
        return result.scalar_one_or_none()

    async def get_visible_job_by_id(self, job_id):
        """Return a visible `Job` (open, not deleted and active) by id."""
        result = await self.db.execute(
            select(Job).where(
                Job.id == job_id,
                Job.status == JobStatus.OPEN,
                Job.is_deleted.is_(False),
                Job.is_active.is_(True),
                or_(Job.application_deadline.is_(None), Job.application_deadline >= datetime.now(timezone.utc)),
            )
        )
        return result.scalar_one_or_none()

    async def update_job(self,job_data):
        """Update allowed fields on a `Job` record.

        Fields present in `job_data` will overwrite existing values.
        Returns the updated job or `None` if not found.
        """
        result=await self.db.execute(select(Job).where(Job.id==job_data.id))
        job=result.scalar_one_or_none()
        if not job:
            return None
        if job_data.title is not None:
            job.title=job_data.title
        if job_data.department is not None:
            job.department=job_data.department
        if job_data.branch_name is not None:
            job.branch_name=job_data.branch_name
        if job_data.city is not None:
            job.city=job_data.city
        if job_data.state is not None:
            job.state=job_data.state
        if job_data.country is not None:
            job.country=job_data.country
        if job_data.work_mode is not None:
            job.work_mode=job_data.work_mode
        if job_data.experience_min is not None:
            job.experience_min=job_data.experience_min
        if job_data.experience_max is not None:
            job.experience_max=job_data.experience_max
        if job_data.skills is not None:
            job.skills=job_data.skills
        if job_data.salary_min is not None:
            job.salary_min=job_data.salary_min
        if job_data.salary_max is not None:
            job.salary_max=job_data.salary_max
        if job_data.salary_disclosed is not None:
            job.salary_disclosed=job_data.salary_disclosed
        if job_data.no_salary is not None:
            job.no_salary=job_data.no_salary
        if job_data.experience_required is not None:
            job.experience_required=job_data.experience_required
        if "application_deadline" in job_data.model_fields_set:
            job.application_deadline=job_data.application_deadline
        if job_data.employment_type is not None:
            job.employment_type=job_data.employment_type
        if job_data.description is not None:
            job.description=job_data.description
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def publish_job(self, job_data):
        """Publish a job and restore visibility flags."""
        result = await self.db.execute(select(Job).where(Job.id == job_data.id))
        job = result.scalar_one_or_none()
        if not job:
            return None

        job.status = JobStatus.OPEN
        job.close_reason = None
        job.closed_at = None
        job.is_deleted = False
        job.deleted_at = None
        job.is_active = True

        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def close_job(self, job_data):
        """Close a job, record the close reason and hide it from applicants."""
        result = await self.db.execute(select(Job).where(Job.id == job_data.id))
        job = result.scalar_one_or_none()
        if not job:
            return None

        job.status = JobStatus.CLOSED
        job.close_reason = job_data.close_reason
        job.closed_at = datetime.now(timezone.utc)
        job.is_active = False

        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def soft_delete_job(self, job_data):
        """Soft-delete a job without removing its database row."""
        result = await self.db.execute(select(Job).where(Job.id == job_data.id))
        job = result.scalar_one_or_none()
        if not job:
            return None

        job.is_deleted = True
        job.deleted_at = datetime.now(timezone.utc)
        job.is_active = False

        await self.db.commit()
        await self.db.refresh(job)
        return job
