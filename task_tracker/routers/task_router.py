"""Defines API routes for task management."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from task_tracker.schemas.task_schema import CreateTaskSchema, TaskSchema, UpdateTaskSchema
from task_tracker.services.task_service import TaskService, get_task_service

task_api = APIRouter(prefix="/tasks", tags=["tasks"])

Service = Annotated[TaskService, Depends(get_task_service)]


@task_api.get("")
async def get_tasks(service: Service) -> list[TaskSchema]:
    return await service.get_tasks_list()


@task_api.post("", status_code=status.HTTP_201_CREATED)
async def create_task(task: CreateTaskSchema, service: Service) -> TaskSchema:
    return await service.add_new_task(task.model_dump())


@task_api.get("/{task_id}")
async def get_task_by_id(task_id: str, service: Service) -> TaskSchema:
    return await service.get_task_by_id(task_id)


@task_api.put("/{task_id}")
async def update_task(task_id: str, task: UpdateTaskSchema, service: Service) -> TaskSchema:
    return await service.update_task(task_id, task.model_dump())


@task_api.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: str, service: Service) -> None:
    await service.delete_task(task_id)
