"""Tests run with an in-memory repository and a scripted model: no MongoDB, no API key."""

import pytest
from bson import ObjectId
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage

from main import app
from task_tracker.chatbot.chat import get_graph
from task_tracker.chatbot.graph import build_graph
from task_tracker.chatbot.schemas import IntentSchema
from task_tracker.repositories.task_repository import TaskRepository
from task_tracker.schemas.task_schema import CreateTaskSchema, UpdateTaskSchema
from task_tracker.services.task_service import TaskService, get_task_service


class Result:
    def __init__(self, **fields):
        self.__dict__.update(fields)


class FakeCollection:
    def __init__(self):
        self.docs = {}

    async def find(self):
        for doc in list(self.docs.values()):
            yield doc

    async def insert_one(self, doc):
        doc["_id"] = ObjectId()
        self.docs[doc["_id"]] = doc
        return Result(inserted_id=doc["_id"])

    async def find_one(self, query):
        return self.docs.get(query["_id"])

    async def update_one(self, query, update):
        doc = self.docs.get(query["_id"])
        if doc:
            doc.update(update["$set"])
        return Result(matched_count=int(doc is not None))

    async def delete_one(self, query):
        return Result(deleted_count=int(self.docs.pop(query["_id"], None) is not None))


class FakeModel:
    """Picks the intent from the first word of the user's message."""

    def with_structured_output(self, schema, **_):
        class Structured:
            async def ainvoke(_, messages):
                text = messages[-1].content.splitlines()[-1]
                if schema is IntentSchema:
                    word = text.split()[0]
                    return IntentSchema(intent=word if word in ("create", "update", "delete", "query") else "unknown")
                if schema is CreateTaskSchema:
                    return CreateTaskSchema(title=text.removeprefix("create "))
                return UpdateTaskSchema(title="buy milk", description="", status="done")

        return Structured()

    async def ainvoke(self, messages):
        return AIMessage(content=messages[1].content)


@pytest.fixture
def client():
    service = TaskService(TaskRepository({"tasks": FakeCollection()}))
    graph = build_graph(FakeModel(), service)
    app.dependency_overrides[get_task_service] = lambda: service
    app.dependency_overrides[get_graph] = lambda: graph
    # no "with": the lifespan, which connects to MongoDB, is not run
    yield TestClient(app)
    app.dependency_overrides.clear()
