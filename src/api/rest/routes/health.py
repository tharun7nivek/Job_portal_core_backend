"""Health check route for service readiness checks."""

from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
def health_check():
    """Return a simple status payload for uptime checks."""
    return {"status": "ok"}

