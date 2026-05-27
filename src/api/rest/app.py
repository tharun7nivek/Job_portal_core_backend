"""FastAPI application factory module for the core backend."""

from fastapi import FastAPI
from src.api.rest.routes import application_route, applicant_route, health, job_route, filter_route, user_route
app = FastAPI()

from src.api.rest.middleware import cors

from .routes import health, sse, websocket  # noqa: F401

# Register feature routers with their public API tags.
app.include_router(health.router, tags=["health"])
app.include_router(filter_route.router, tags=["jobs-filter"])
app.include_router(job_route.router, tags=["jobs"])
app.include_router(applicant_route.router, tags=["applicants"])
app.include_router(application_route.router, tags=["applications"])
app.include_router(user_route.router, tags=["users"])
