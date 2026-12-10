"""Main application entry point for the Task Tracker API using FastAPI."""

import logging

from dotenv import load_dotenv
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from dependencies import get_cors_options, lifespan
from routes import routers
from task_tracker.core.errors import InvalidTaskIdError, TaskNotFoundError

load_dotenv()
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Task Tracker", lifespan=lifespan)
app.add_middleware(CORSMiddleware, **get_cors_options())
app.include_router(routers)


@app.exception_handler(TaskNotFoundError)
async def task_not_found(_: Request, exc: TaskNotFoundError) -> JSONResponse:
    return JSONResponse({"detail": str(exc)}, status_code=status.HTTP_404_NOT_FOUND)


@app.exception_handler(InvalidTaskIdError)
async def invalid_task_id(_: Request, exc: InvalidTaskIdError) -> JSONResponse:
    return JSONResponse({"detail": str(exc)}, status_code=status.HTTP_400_BAD_REQUEST)
