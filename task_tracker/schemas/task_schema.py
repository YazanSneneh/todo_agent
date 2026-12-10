"""Schemas for tasks."""

from pydantic import BaseModel, ConfigDict, Field

from task_tracker.core.enums import TaskEnum


class CreateTaskSchema(BaseModel):
    model_config = ConfigDict(use_enum_values=True, validate_default=True)

    title: str = Field(min_length=1, description="Short title of the task")
    description: str = Field(default="", description="Details of the task")
    status: TaskEnum = Field(default=TaskEnum.PENDING, description="Progress of the task")


class UpdateTaskSchema(CreateTaskSchema):
    """Full replacement of a task, so every field is required."""

    description: str
    status: TaskEnum


class TaskSchema(UpdateTaskSchema):
    id: str
