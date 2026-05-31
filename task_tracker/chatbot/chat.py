from fastapi import WebSocket, WebSocketDisconnect, APIRouter
from .graph import TaskGraph

chat_router = APIRouter(prefix="/ws/chat", tags=["chat"])


@chat_router.websocket("")
async def chat_websocket(websocket: WebSocket):
    """WebSocket endpoint for chatbot communication."""
    await websocket.accept()
    try:

        while True:
            user_data = await websocket.receive_json()
            agent: TaskGraph = TaskGraph(user_data)
            result = await agent.process_message()

            await websocket.send_text(f"Message received: {result}")
    except WebSocketDisconnect:
        await websocket.close()
