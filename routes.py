from fastapi import APIRouter

from task_tracker.routers.task_router import task_api
from task_tracker.chatbot.chat import chat_router

routers = APIRouter()

routers.include_router(task_api)
routers.include_router(chat_router)
