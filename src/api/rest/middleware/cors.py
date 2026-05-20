"""CORS middleware configuration for the core backend FastAPI app.

This module registers the `CORSMiddleware` on the application instance
to allow cross-origin requests during development. The permissive
"allow_origins" setting may be tightened for production.
"""

from fastapi.middleware.cors import CORSMiddleware

from src.api.rest.app import app

# Register permissive CORS policy (use stricter settings in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

