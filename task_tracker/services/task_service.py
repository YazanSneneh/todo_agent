"""Service layer for task-related operations."""

from task_tracker.repositories.task_repository import TaskRepository, get_task_repository


class TaskService:
    def __init__(self, repository: TaskRepository) -> None:
        self.repository = repository

    async def get_tasks_list(self) -> list[dict]:
        return await self.repository.get_many()

    async def get_task_by_id(self, task_id: str) -> dict:
        return await self.repository.get_one_by_id(task_id)

    async def add_new_task(self, task: dict) -> dict:
        task_id = await self.repository.insert_one(task)
        return await self.repository.get_one_by_id(task_id)

    async def update_task(self, task_id: str, fields: dict) -> dict:
        await self.repository.update_one(task_id, fields)
        return await self.repository.get_one_by_id(task_id)

    async def delete_task(self, task_id: str) -> None:
        await self.repository.delete_one(task_id)


def get_task_service() -> TaskService:
    return TaskService(get_task_repository())
