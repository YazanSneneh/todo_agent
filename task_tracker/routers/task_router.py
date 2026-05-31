"""Defines API routes for task management."""

from fastapi import APIRouter, HTTPException, status

from task_tracker.schemas.task_schema import CreateTaskSchema, UpdateTaskSchema
from task_tracker.services.task_service import TaskService

task_api = APIRouter(prefix="/tasks", tags=["tasks"])


@task_api.get(path="")
async def get_tasks() -> list:
    """Retrieve a list of all tasks."""

    response = []
    task_service: TaskService = TaskService()
    tasks = await task_service.get_tasks_list()
    if tasks:
        response.extend(tasks)
    return response


@task_api.post(path="")
async def create_task(task: CreateTaskSchema):
    """Create a new task."""
    try:
        task_service: TaskService = TaskService()
        return await task_service.add_new_task(task.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid task data: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error creating task: {str(e)}")


@task_api.get(path="/{task_id}")
async def get_task_by_id(task_id: str):
    """Retrieve a task by its ID."""
    try:
        task_service: TaskService = TaskService()
        task = await task_service.get_task_by_id(task_id)
        if not task:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
        return task
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid task ID: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving task: {str(e)}")


@task_api.put(path="/{task_id}")
async def update_task(task_id: str, task_data: UpdateTaskSchema):
    """Update an existing task."""
    try:
        task_service: TaskService = TaskService()
        updated_task = await task_service.update_task(task_id, task_data.model_dump())
        if not updated_task:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
        return updated_task
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid task data: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error updating task: {str(e)}")


@task_api.delete(path="/{task_id}")
async def delete_task(task_id: str):
    """Delete a task by its ID."""
    try:
        task_service: TaskService = TaskService()
        deleted = await task_service.delete_task(task_id)
        if not deleted:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
        return {"detail": "Task deleted successfully"}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid task ID: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error deleting task: {str(e)}")
