"""Schema for tasks"""

from typing import Optional
from pydantic import BaseModel
from task_tracker.core.enums import TaskEnum


class CreateTaskSchema(BaseModel):
    """schema for creating a new task"""

    title: str
    description: Optional[str] = ""
    status: TaskEnum = TaskEnum.PENDING

    class Config:
        """Pydantic configuration"""

        use_enum_values = True


class UpdateTaskSchema(BaseModel):
    """schema for updating an existing task"""

    title: str
    description: str
    status: TaskEnum

    class Config:
        """Pydantic configuration"""

        use_enum_values = True
