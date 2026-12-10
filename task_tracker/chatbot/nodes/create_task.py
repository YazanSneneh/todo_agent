from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from task_tracker.core.prompts import CREATE_TASK_PROMPT
from task_tracker.schemas.task_schema import CreateTaskSchema
from task_tracker.services.task_service import TaskService

from ..schemas import ChatAgentState
from .base_node import BaseNode


class CreateTaskNode(BaseNode):
    def __init__(self, model: BaseChatModel, service: TaskService) -> None:
        self.model = model.with_structured_output(CreateTaskSchema, method="function_calling")
        self.service = service

    async def __call__(self, state: ChatAgentState) -> dict:
        draft = await self.model.ainvoke(
            [SystemMessage(content=CREATE_TASK_PROMPT), HumanMessage(content=state["message"])]
        )
        task = await self.service.add_new_task(draft.model_dump())
        return {"task": task, "response": f"Created task '{task['title']}'."}
