# Task Tracker Agent

A task API with a chat interface. You can manage tasks over REST, or describe what you want over a
WebSocket and a LangGraph agent does it.

```
message -> classify intent -> create | update | delete | query | unknown -> reply
```

**Stack:** FastAPI, LangGraph, OpenAI via LangChain, MongoDB (async PyMongo).
**Layers:** router -> service -> repository.

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # add your OPENAI_API_KEY
uvicorn main:app --reload     # needs MongoDB at DB_URL
```

API docs: http://localhost:8000/docs

## REST

| Method | Path | Description |
|---|---|---|
| GET | `/tasks` | List tasks |
| POST | `/tasks` | Create a task |
| GET | `/tasks/{id}` | Get one task |
| PUT | `/tasks/{id}` | Replace a task |
| DELETE | `/tasks/{id}` | Delete a task |

## Chat: `ws://localhost:8000/ws/chat`

Send `{"message": "...", "task_id": "optional"}`:

```json
{"message": "remind me to renew the domain on Sunday"}
```

You get back `{"intent": "create", "response": "...", "task": {...}}`, or `{"error": "..."}`.
Update and delete need a `task_id`. Query without one looks at all tasks.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

Tests use an in-memory repository and a scripted model, so they need no database or API key.

## Not done yet

Authentication, pagination and conversation memory.
