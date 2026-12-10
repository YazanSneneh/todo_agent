import logging

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from task_tracker.core.prompts import INTENT_MAPPER_PROMPT

from ..schemas import ChatAgentState, IntentSchema
from .base_node import BaseNode

logger = logging.getLogger(__name__)


class IntentClassifierNode(BaseNode):
    def __init__(self, model: BaseChatModel) -> None:
        self.model = model.with_structured_output(IntentSchema, method="function_calling")

    async def __call__(self, state: ChatAgentState) -> dict:
        task_id = state.get("task_id")
        content = f"TASK_ID: {task_id}\n{state['message']}" if task_id else state["message"]
        result = await self.model.ainvoke([SystemMessage(content=INTENT_MAPPER_PROMPT), HumanMessage(content=content)])
        logger.info("Classified intent: %s", result.intent)
        return {"intent": result.intent}
