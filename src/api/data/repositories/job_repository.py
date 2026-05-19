from datetime import datetime, timezone

from sqlalchemy import select

from src.api.data.models.postgres import Job, JobStatus

class JobRepository:
    def __init__(self, db):
        self.db = db

    async def get_all_jobs(self):
        result = await self.db.execute(select(Job))
        return result.scalars().all()

    async def get_visible_jobs(self):
        result = await self.db.execute(
            select(Job).where(
                Job.status == JobStatus.OPEN,
                Job.is_deleted.is_(False),
                Job.is_active.is_(True),
            )
        )
        return result.scalars().all()
    
    async def post_job(self, job_data, created_by):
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
        result = await self.db.execute(select(Job).where(Job.id == job_id))
        return result.scalar_one_or_none()

    async def get_visible_job_by_id(self, job_id):
        result = await self.db.execute(
            select(Job).where(
                Job.id == job_id,
                Job.status == JobStatus.OPEN,
                Job.is_deleted.is_(False),
                Job.is_active.is_(True),
            )
        )
        return result.scalar_one_or_none()

    async def update_job(self,job_data):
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
        if job_data.employment_type is not None:
            job.employment_type=job_data.employment_type
        if job_data.description is not None:
            job.description=job_data.description
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def publish_job(self, job_data):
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
