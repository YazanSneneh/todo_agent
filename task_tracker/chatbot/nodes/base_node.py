from abc import ABC, abstractmethod

from ..schemas import ChatAgentState


class BaseNode(ABC):
    """A graph node receives the state and returns only the keys it changes."""

    @abstractmethod
    async def __call__(self, state: ChatAgentState) -> dict: ...
