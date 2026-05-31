"""Main application entry point for the Task Tracker API using FastAPI."""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from routes import routers
from dependencies import lifespan, get_cors_options

logging.basicConfig(level=logging.INFO)

load_dotenv()

app = FastAPI(lifespan=lifespan)

app.add_middleware(CORSMiddleware, **get_cors_options())
app.include_router(routers)
