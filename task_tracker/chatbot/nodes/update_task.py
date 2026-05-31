from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.output_parsers import JsonOutputParser
from langchain_openai import ChatOpenAI

from app.services.task_service import TaskService
from app.core.prompts import UPDATE_TASK_PROMPT

from ..helpers import format_current_task_context
from ..schemas import ChatAgentState, UpdateTaskSchema

from .base_node import BaseNode


class UpdateTaskNode(BaseNode):
    """Node Class to update task with AI model"""

    def __init__(self, agent_model: ChatOpenAI, task_service: TaskService) -> None:
        self.agent_model = agent_model
        self.task_service = task_service

    async def __call__(self, state: ChatAgentState) -> ChatAgentState:
        task_id = state.get("task_id")

        if not task_id:
            raise ValueError("task id is missing")

        state["task"] = await self.get_task(state)
        updated_task_data = await self.get_agent_response(state)
        updated_task = await self.task_service.update_task(task_id=task_id, task_data=updated_task_data)
        state["response"] = updated_task
        return state

    async def get_agent_response(self, state: ChatAgentState) -> UpdateTaskSchema:
        """handle model to update task"""

        parser = JsonOutputParser(pydantic_object=UpdateTaskSchema)
        task = state["task"]

        model_response = await self.agent_model.ainvoke(
            [
                SystemMessage(content=UPDATE_TASK_PROMPT),
                SystemMessage(content=format_current_task_context(task)),
                HumanMessage(content=f"{state['message'][-1].content}\n\n{parser.get_format_instructions()}"),
            ]
        )
        response: UpdateTaskSchema = parser.parse(model_response.content)

        return response

    async def get_task(self, state):
        """get task from database by id"""
        task = await self.task_service.get_task_by_id(task_id=state["task_id"])
        if not task:
            raise ValueError("task not found!")
        return task
