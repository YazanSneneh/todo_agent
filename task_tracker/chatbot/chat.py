import json
import logging
import os
from functools import lru_cache

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from langchain_openai import ChatOpenAI
from langgraph.graph.state import CompiledStateGraph
from pydantic import ValidationError

from task_tracker.core.errors import TaskError
from task_tracker.services.task_service import get_task_service

from .graph import build_graph
from .schemas import ChatRequest

logger = logging.getLogger(__name__)
chat_router = APIRouter(prefix="/ws/chat", tags=["chat"])


@lru_cache
def get_graph() -> CompiledStateGraph:
    """Built once and reused for every message."""
    model = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-5.4-nano"), temperature=0, timeout=30, max_retries=2)
    return build_graph(model, get_task_service())


@chat_router.websocket("")
async def chat_websocket(websocket: WebSocket, graph: CompiledStateGraph = Depends(get_graph)):
    await websocket.accept()
    try:
        while True:
            await websocket.send_json(await _reply(graph, await websocket.receive_text()))
    except WebSocketDisconnect:
        logger.info("Chat client disconnected")


async def _reply(graph: CompiledStateGraph, raw: str) -> dict:
    """One bad message must not close the socket, so every failure becomes a reply."""
    try:
        request = ChatRequest.model_validate(json.loads(raw))
        state = await graph.ainvoke(request.model_dump())
    except (json.JSONDecodeError, ValidationError):
        return {"error": 'Send JSON like {"message": "...", "task_id": "optional"}'}
    except TaskError as exc:
        return {"error": str(exc)}
    except Exception:
        logger.exception("Chat request failed")
        return {"error": "Something went wrong, please try again."}
    return {"intent": state["intent"], "response": state["response"], "task": state.get("task")}
