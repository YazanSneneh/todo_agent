from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from task_tracker.core.prompts import UPDATE_TASK_PROMPT
from task_tracker.schemas.task_schema import UpdateTaskSchema
from task_tracker.services.task_service import TaskService

from ..helpers import format_current_task_context
from ..schemas import ChatAgentState
from .base_node import BaseNode


class UpdateTaskNode(BaseNode):
    def __init__(self, model: BaseChatModel, service: TaskService) -> None:
        self.model = model.with_structured_output(UpdateTaskSchema, method="function_calling")
        self.service = service

    async def __call__(self, state: ChatAgentState) -> dict:
        task_id = state.get("task_id")
        if not task_id:
            return {"response": "Tell me which task to update by sending its task_id."}

        current = await self.service.get_task_by_id(task_id)
        changes = await self.model.ainvoke(
            [
                SystemMessage(content=UPDATE_TASK_PROMPT),
                SystemMessage(content=format_current_task_context(current)),
                HumanMessage(content=state["message"]),
            ]
        )
        task = await self.service.update_task(task_id, changes.model_dump())
        return {"task": task, "response": f"Updated task '{task['title']}'."}
