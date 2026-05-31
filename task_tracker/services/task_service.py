from app.repositories.task_repository import TaskRepository, get_task_repository


class TaskService:
    """Service layer for task-related operations."""

    def __init__(self, task_repository=get_task_repository) -> None:
        self.task_repository: TaskRepository = task_repository()

    async def get_tasks_list(self):
        """Returns list of tasks"""
        return await self.task_repository.get_many()

    async def get_task_by_id(self, task_id: str):
        """Returns a task by its ID."""
        return await self.task_repository.get_one_by_id(task_id)

    async def add_new_task(self, task) -> str:
        """add a new task"""
        task_id = await self.task_repository.insert_one(task)
        return task_id

    async def update_task(self, task_id: str, task_data: dict):
        """update an existing task"""
        result = await self.task_repository.update_one(task_id, task_data)
        if result.modified_count == 0:
            return None  # No task was updated, likely because it wasn't found
        return await self.get_task_by_id(task_id)

    async def delete_task(self, task_id: str):
        """delete a task by its ID"""
        result = await self.task_repository.delete_one(task_id)
        return result.deleted_count > 0  # Return True if a task was deleted
