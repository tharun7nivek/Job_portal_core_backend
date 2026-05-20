from fastapi import FastAPI
from src.api.rest.routes import application_route, applicant_route, health, job_route
app = FastAPI()

from src.api.rest.middleware import cors

from .routes import health, sse, websocket  # noqa: F401

app.include_router(health.router, tags=["health"])
app.include_router(job_route.router, tags=["jobs"])
app.include_router(applicant_route.router, tags=["applicants"])
app.include_router(application_route.router, tags=["applications"])
