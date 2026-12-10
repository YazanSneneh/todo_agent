def test_chat_lifecycle(client):
    with client.websocket_connect("/ws/chat") as ws:

        def send(message, task_id=None):
            ws.send_json({"message": message, "task_id": task_id})
            return ws.receive_json()

        task_id = send("create buy milk")["task"]["id"]
        assert send("update it is done", task_id)["task"]["status"] == "done"
        assert "buy milk" in send("query what is on my list")["response"]
        assert send("delete it", task_id)["intent"] == "delete"
        assert client.get("/tasks").json() == []


def test_chat_survives_bad_input(client):
    with client.websocket_connect("/ws/chat") as ws:
        ws.send_text("not json")
        assert "error" in ws.receive_json()
        ws.send_json({"message": "delete it", "task_id": "0" * 24})
        assert "not found" in ws.receive_json()["error"]
        ws.send_json({"message": "hello there"})
        assert ws.receive_json()["intent"] == "unknown"
