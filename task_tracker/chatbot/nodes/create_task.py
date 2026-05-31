from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.output_parsers import JsonOutputParser
from langchain_openai import ChatOpenAI

from app.services.task_service import TaskService
from app.core.prompts import CREATE_TASK_PROMPT

from ..schemas import ChatAgentState, CreateTaskSchema

from .base_node import BaseNode


class CreateTaskNode(BaseNode):
    """Node for handling task creation based on create intent."""

    def __init__(self, agent_model: ChatOpenAI, task_service: TaskService):
        self.agent_model = agent_model
        self.task_service = task_service

    async def __call__(self, state: ChatAgentState) -> ChatAgentState:
        """Handle task creation based on create intent."""

        task_data = await self.get_agent_response(state)
        created_task = await self.task_service.add_new_task(task_data)
        state["response"] = created_task

        return state

    async def get_agent_response(self, state: ChatAgentState) -> CreateTaskSchema:
        """Get response from the agent based on the input state."""

        parser = JsonOutputParser(pydantic_object=CreateTaskSchema)

        model_response = await self.agent_model.ainvoke(
            [
                SystemMessage(content=CREATE_TASK_PROMPT),
                HumanMessage(content=f"{state['message'][-1].content}\n\n{parser.get_format_instructions()}"),
            ]
        )
        return parser.parse(model_response.content)
