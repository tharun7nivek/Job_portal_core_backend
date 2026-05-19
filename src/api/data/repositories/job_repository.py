from sqlalchemy import select

from src.api.data.models.postgres import Job

class JobRepository:
    def __init__(self, db):
        self.db = db

    async def get_all_jobs(self):
        result = await self.db.execute(select(Job))
        return result.scalars().all()
    
    async def post_job(self, job_data):
        new_job = Job(
            title=job_data.title,
            department=job_data.department,
            location=job_data.location,
            employment_type=job_data.employment_type,
            description=job_data.description,
            status=job_data.status
        )
        self.db.add(new_job)
        await self.db.commit()
        await self.db.refresh(new_job)
        return new_job
    
    async def get_job_by_id(self, job_id):
        result = await self.db.execute(select(Job).where(Job.id == job_id))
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
        if job_data.location is not None:
            job.location=job_data.location
        if job_data.employment_type is not None:
            job.employment_type=job_data.employment_type
        if job_data.description is not None:
            job.description=job_data.description
        if job_data.status is not None:
            job.status=job_data.status
        await self.db.commit()
        await self.db.refresh(job)
        return job