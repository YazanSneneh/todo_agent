"""Defines enumerations used in the application."""

from enum import Enum


class TaskEnum(Enum):
    """Enumeration for task statuses."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"
