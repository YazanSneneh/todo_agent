import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from task_tracker.db.mongo_client import DatabaseConnection


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Application lifespan management for startup and shutdown events."""

    DatabaseConnection.connect()
    yield
    await DatabaseConnection.close()


def get_cors_options():
    """Returns CORS options for FastAPI middleware."""
    origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    return {
        "allow_origins": [origin.strip() for origin in origins],
        "allow_credentials": True,
        "allow_methods": ["*"],
        "allow_headers": ["*"],
    }
