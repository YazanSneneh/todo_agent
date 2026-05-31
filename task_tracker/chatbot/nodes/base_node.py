from abc import ABC
from ..schemas import ChatAgentState


class BaseNode(ABC):
    """Base class for all nodes in the chatbot graph."""

    async def __call__(self, state: ChatAgentState) -> ChatAgentState:
        raise NotImplementedError("Each node must implement the __call__ method.")
