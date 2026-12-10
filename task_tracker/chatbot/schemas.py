from typing import Literal, NotRequired, TypedDict

from pydantic import BaseModel, Field

Intent = Literal["create", "update", "delete", "query", "unknown"]


class IntentSchema(BaseModel):
    intent: Intent


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    task_id: str | None = None


class ChatAgentState(TypedDict):
    message: str
    task_id: NotRequired[str | None]
    intent: NotRequired[Intent]
    response: NotRequired[str]
    task: NotRequired[dict | None]
