"""Domain errors, mapped to HTTP responses in main.py."""


class TaskError(Exception):
    """Base class for task errors."""


class TaskNotFoundError(TaskError):
    def __init__(self, task_id: str) -> None:
        super().__init__(f"Task {task_id} not found")


class InvalidTaskIdError(TaskError):
    def __init__(self, task_id: str) -> None:
        super().__init__(f"'{task_id}' is not a valid task id")
