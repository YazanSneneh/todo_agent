MISSING_ID = "0" * 24


def create(client, title="buy milk"):
    return client.post("/tasks", json={"title": title}).json()


def test_create_and_list(client):
    task = create(client)
    assert task["status"] == "pending"
    assert client.get("/tasks").json() == [task]


def test_saving_unchanged_task_is_not_404(client):
    task = create(client)
    body = {key: task[key] for key in ("title", "description", "status")}
    assert client.put(f"/tasks/{task['id']}", json=body).status_code == 200


def test_missing_and_invalid_ids(client):
    assert client.get(f"/tasks/{MISSING_ID}").status_code == 404
    assert client.delete(f"/tasks/{MISSING_ID}").status_code == 404
    assert client.get("/tasks/nope").status_code == 400


def test_delete(client):
    task = create(client)
    assert client.delete(f"/tasks/{task['id']}").status_code == 204
    assert client.get("/tasks").json() == []


def test_empty_title_is_rejected(client):
    assert client.post("/tasks", json={"title": ""}).status_code == 422
