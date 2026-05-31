from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.mongo_client import DatabaseConnection


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Application lifespan management for startup and shutdown events."""

    DatabaseConnection.connect()
    yield
    await DatabaseConnection.close()


def get_cors_options():
    """Returns CORS options for FastAPI middleware."""
    return {
        "allow_origins": ["*"],
        "allow_credentials": True,
        "allow_methods": ["*"],
        "allow_headers": ["*"],
    }
