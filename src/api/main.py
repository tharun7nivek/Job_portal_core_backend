"""Command-line entry point for running the core backend API."""

from src.api.rest.app import app

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

