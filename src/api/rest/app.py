from fastapi import FastAPI
from src.api.rest.routes import health, job_route
app = FastAPI()

from src.api.rest.middleware import cors

from .routes import health, sse, websocket  # noqa: F401

app.include_router(health.router, tags=["health"])
app.include_router(job_route.router, tags=["jobs"])
