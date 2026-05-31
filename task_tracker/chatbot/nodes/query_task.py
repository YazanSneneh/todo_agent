from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from app.services.task_service import TaskService
from app.core.prompts import QUERY_TASK_PROMPT

from ..helpers import format_current_task_context
from ..schemas import ChatAgentState

from .base_node import BaseNode


class QueryTaskNode(BaseNode):
    """Responsible for answering all user queries"""

    def __init__(self, agent_model: ChatOpenAI, task_service: TaskService) -> None:
        self.agent_model = agent_model
        self.task_service = task_service

    async def __call__(self, state: ChatAgentState) -> ChatAgentState:
        """Handle task query and answer user question using AI."""
        task_id = state.get("task_id")
        if not task_id:
            raise ValueError("task_id is required for querying a task")

        task = await self.get_task(task_id)
        agent_response = await self.get_agent_response(state, task)
        state["response"] = agent_response.content
        return state

    async def get_agent_response(self, state: ChatAgentState, task):
        """generate agent response and return the response"""
        model_response = await self.agent_model.ainvoke(
            [
                SystemMessage(content=QUERY_TASK_PROMPT),
                SystemMessage(content=task),
                HumanMessage(content=f"{state['message'][-1].content}"),
            ]
        )

        return model_response

    async def get_task(self, task_id: str):
        """return task formatted"""
        query_task = await self.task_service.get_task_by_id(task_id)
        return format_current_task_context(query_task)
