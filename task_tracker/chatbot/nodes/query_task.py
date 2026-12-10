from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from task_tracker.core.prompts import QUERY_TASK_PROMPT
from task_tracker.services.task_service import TaskService

from ..helpers import format_current_task_context
from ..schemas import ChatAgentState
from .base_node import BaseNode


class QueryTaskNode(BaseNode):
    """Answers questions about one task, or about all of them when no task_id is sent."""

    def __init__(self, model: BaseChatModel, service: TaskService) -> None:
        self.model = model
        self.service = service

    async def __call__(self, state: ChatAgentState) -> dict:
        task_id = state.get("task_id")
        tasks = [await self.service.get_task_by_id(task_id)] if task_id else await self.service.get_tasks_list()
        context = "\n".join(format_current_task_context(task) for task in tasks) or "There are no tasks."
        answer = await self.model.ainvoke(
            [
                SystemMessage(content=QUERY_TASK_PROMPT),
                SystemMessage(content=context),
                HumanMessage(content=state["message"]),
            ]
        )
        return {"response": answer.text}
