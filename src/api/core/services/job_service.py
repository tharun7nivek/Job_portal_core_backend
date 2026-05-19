from src.api.core.exceptions.job_exceptions import JobNotFoundException
from src.api.data.repositories.job_repository import JobRepository
from src.api.data.models.postgres import Job

class JobService:
    def __init__(self,db):
        self.db = db

    async def get_all_jobs_service(self):
        repo=JobRepository(self.db)
        jobs=await repo.get_visible_jobs()
        return jobs

    async def get_all_jobs_admin_service(self):
        repo=JobRepository(self.db)
        jobs=await repo.get_all_jobs()
        return jobs
    
    async def get_job_by_id_service(self,job_id):
        repo=JobRepository(self.db)
        job=await repo.get_visible_job_by_id(job_id)
        return job
    
    async def post_job_service(self,job_data,current_admin):
        repo=JobRepository(self.db)
        return await repo.post_job(job_data,current_admin.id)
    
    async def update_job_service(self,job_data):
        repo=JobRepository(self.db)
        return await repo.update_job(job_data)
    
    async def publish_job_service(self,job_data):
        repo=JobRepository(self.db)
        job=await repo.publish_job(job_data)
        if job:
            return job
        raise JobNotFoundException()
    
    async def close_job_service(self,job_data):
        repo=JobRepository(self.db)
        job=await repo.close_job(job_data)
        if job:
            return job
        raise JobNotFoundException()
    
    async def soft_delete_job_service(self,job_data):
        repo=JobRepository(self.db)
        job=await repo.soft_delete_job(job_data)
        if job:
            return job
        raise JobNotFoundException()
    
