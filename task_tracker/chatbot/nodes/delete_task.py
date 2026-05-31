from app.chatbot.schemas import ChatAgentState
from app.services.task_service import TaskService

from .base_node import BaseNode


class DeleteTaskNode(BaseNode):
    """class to handle deletion via AI"""

    def __init__(self, task_service: TaskService) -> None:
        self.task_service = task_service

    async def __call__(self, state: ChatAgentState) -> ChatAgentState:
        """Handle task deletion based on delete intent."""

        task_id = state.get("task_id")

        if task_id is None:
            raise ValueError("task_id is required for task deletion")

        await self.task_service.update_task(task_id=task_id, task_data={"status": "deleted"})
        state["response"] = "the task has been deleted successfully."
        return state
