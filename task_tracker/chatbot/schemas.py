from typing import Annotated, Any, Optional, Sequence, TypedDict, NotRequired
from pydantic import BaseModel, Field

from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage


class CreateTaskSchema(BaseModel):
    """Schema for creating a new task."""

    title: str = Field(description="The title of the task")
    description: str = Field(description="The description of the task")
    status: str = Field(description="The status of the task")


class UpdateTaskSchema(BaseModel):
    """Schema for updating an existing task."""

    title: Optional[str] = Field(description="The title of the task")
    description: Optional[str] = Field(description="The description of the task")
    status: Optional[str] = Field(description="The status of the task")


class ChatAgentState(TypedDict):
    """State schema for the chatbot agent."""

    task_id: NotRequired[str | None]
    intent: str
    message: Annotated[Sequence[BaseMessage], add_messages]
    task: NotRequired[Any]
    response: Any
