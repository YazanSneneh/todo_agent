"""Implements TaskRepository for task-related database operations."""

from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase

from task_tracker.core.enums import TaskEnum
from task_tracker.core.errors import InvalidTaskIdError, TaskNotFoundError
from task_tracker.db.mongo_client import get_database


class TaskRepository:
    """Repository for task-related database operations."""

    COLLECTION_NAME = "tasks"

    def __init__(self, database: AsyncDatabase) -> None:
        self.collection = database[self.COLLECTION_NAME]

    async def get_many(self) -> list[dict]:
        return [self._format(task) async for task in self.collection.find()]

    async def insert_one(self, task: dict) -> str:
        # insert_one adds _id to the dict it receives, so pass a copy
        result = await self.collection.insert_one(dict(task))
        return str(result.inserted_id)

    async def get_one_by_id(self, task_id: str) -> dict:
        task = await self.collection.find_one({"_id": self._object_id(task_id)})
        if not task:
            raise TaskNotFoundError(task_id)
        return self._format(task)

    async def update_one(self, task_id: str, fields: dict) -> None:
        result = await self.collection.update_one({"_id": self._object_id(task_id)}, {"$set": fields})
        # matched_count, not modified_count: saving unchanged values is not "not found"
        if result.matched_count == 0:
            raise TaskNotFoundError(task_id)

    async def delete_one(self, task_id: str) -> None:
        result = await self.collection.delete_one({"_id": self._object_id(task_id)})
        if result.deleted_count == 0:
            raise TaskNotFoundError(task_id)

    @staticmethod
    def _object_id(task_id: str) -> ObjectId:
        if not ObjectId.is_valid(task_id):
            raise InvalidTaskIdError(task_id)
        return ObjectId(task_id)

    @staticmethod
    def _format(task: dict) -> dict:
        return {
            "id": str(task["_id"]),
            "title": task.get("title"),
            "description": task.get("description", ""),
            "status": task.get("status", TaskEnum.PENDING.value),
        }


def get_task_repository() -> TaskRepository:
    return TaskRepository(get_database())
