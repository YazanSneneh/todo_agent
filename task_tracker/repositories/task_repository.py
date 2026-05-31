"""Implements TaskRepository for task-related database operations."""

import logging
from bson import ObjectId

from pymongo.asynchronous.database import AsyncDatabase
from pymongo.asynchronous.collection import AsyncCollection
from task_tracker.core.enums import TaskEnum
from task_tracker.db.mongo_client import get_database

logger = logging.getLogger(__name__)


class TaskRepository:
    """Repository for task-related database operations."""

    COLLECTION_NAME = "tasks"

    def __init__(self, database: AsyncDatabase) -> None:
        self.collection: AsyncCollection = database[self.COLLECTION_NAME]

    async def get_many(self):
        """retrieve all tasks from the database"""
        tasks = []

        result = self.collection.find()
        tasks = [self.task_formatter(task) async for task in result]

        logger.info("Retrieved %d tasks from the database", len(tasks))
        return tasks

    async def insert_one(self, query: dict):
        """create a new task in the database"""
        result = await self.collection.insert_one(query)
        logger.info("Inserted new task with id: %s", str(result.inserted_id))
        return str(result.inserted_id)

    async def update_one(self, _id, query):
        """update an existing task in the database"""
        filter_query = {"_id": ObjectId(_id)}
        result = await self.collection.update_one(filter_query, {"$set": query})
        logger.info("Updated task with id: %s", str(_id))
        return result

    async def get_one_by_id(self, task_id: str):
        """retrieve a single task from the database"""
        result = await self.collection.find_one({"_id": ObjectId(task_id)})
        if not result:
            logger.warning("Task not found with ID: %s", str(task_id))
            raise ValueError(f"Task with ID {task_id} not found")
        logger.info("Retrieved task: %s", str(result))
        return self.task_formatter(result)

    async def delete_one(self, task_id: str):
        """delete a task from the database"""
        result = await self.collection.delete_one({"_id": ObjectId(task_id)})
        logger.info("Deleted task with ID: %s", str(task_id))
        return result

    def task_formatter(self, task) -> dict:
        """format task data"""
        return {
            "id": str(task.get("_id", "")),
            "title": task.get("title", None),
            "description": task.get("description", ""),
            "status": task.get("status", TaskEnum.PENDING.value),
        }


def get_task_repository():
    """Dependency to get TaskRepository instance"""
    database = get_database()
    return TaskRepository(database)
