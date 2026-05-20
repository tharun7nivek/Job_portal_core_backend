"""Service layer for core job operations (CRUD and lifecycle).

This service delegates to `JobRepository` and converts missing results
into `JobNotFoundException` where appropriate.
"""

from src.api.core.exceptions.job_exceptions import JobNotFoundException
from src.api.data.repositories.job_repository import JobRepository
from src.api.data.models.postgres import Job


class JobService:
    """Provide higher-level job operations used by route handlers."""

    def __init__(self,db):
        """Store the async database session for repository access."""
        self.db = db

    async def get_job_by_id_service(self,job_id):
        """Return a visible job for applicants or `None` if not found."""
        repo=JobRepository(self.db)
        job=await repo.get_visible_job_by_id(job_id)
        return job
    
    async def post_job_service(self,job_data,current_admin):
        """Create a job on behalf of the given admin user."""
        repo=JobRepository(self.db)
        return await repo.post_job(job_data,current_admin.id)
    
    async def update_job_service(self,job_data):
        """Update a job and return the updated instance or `None`."""
        repo=JobRepository(self.db)
        return await repo.update_job(job_data)
    
    async def publish_job_service(self,job_data):
        """Publish a job (set to OPEN). Raises if job not found."""
        repo=JobRepository(self.db)
        job=await repo.publish_job(job_data)
        if job:
            return job
        raise JobNotFoundException()
    
    async def close_job_service(self,job_data):
        """Close a job and return it, or raise if not found."""
        repo=JobRepository(self.db)
        job=await repo.close_job(job_data)
        if job:
            return job
        raise JobNotFoundException()
    
    async def soft_delete_job_service(self,job_data):
        """Soft-delete a job and return it, or raise if not found."""
        repo=JobRepository(self.db)
        job=await repo.soft_delete_job(job_data)
        if job:
            return job
        raise JobNotFoundException()
    
