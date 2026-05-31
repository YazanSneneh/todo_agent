import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, BaseMessage

from app.core.prompts import INTENT_MAPPER_PROMPT
from ..schemas import ChatAgentState

from .base_node import BaseNode


class IntentClassifierNode(BaseNode):
    """Node for classifying user intent from the message content."""

    def __init__(self, agent_model: ChatOpenAI):
        self.agent_model = agent_model

    async def __call__(self, state: ChatAgentState) -> ChatAgentState:
        intent = await self.get_agent_response(state)
        state["intent"] = intent.content.strip().lower()
        logging.info(f"Current agent intent is {state["intent"]}")
        return state

    async def get_agent_response(self, state: ChatAgentState) -> BaseMessage:
        """Build the list of messages for intent classification."""
        system_message = SystemMessage(content=INTENT_MAPPER_PROMPT)
        prompt_messages = [system_message, self.build_human_message(state)]
        return await self.agent_model.ainvoke(prompt_messages)

    def build_human_message(self, state: ChatAgentState) -> str:
        """Build a HumanMessage for intent classification."""
        message = ""
        task_id = state.get("task_id")

        if task_id:
            message = f"{task_id} "

        content = state["message"][-1].content
        if isinstance(content, list):
            content = " ".join(str(item) for item in content)
        return message + content
