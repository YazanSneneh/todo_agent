from task_tracker.services.task_service import TaskService

from ..schemas import ChatAgentState
from .base_node import BaseNode


class DeleteTaskNode(BaseNode):
    def __init__(self, service: TaskService) -> None:
        self.service = service

    async def __call__(self, state: ChatAgentState) -> dict:
        task_id = state.get("task_id")
        if not task_id:
            return {"response": "Tell me which task to delete by sending its task_id."}

        await self.service.delete_task(task_id)
        return {"response": "The task has been deleted."}
