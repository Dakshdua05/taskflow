def create_task(client, auth_headers, **overrides):
    payload = {
        "title": "Build API",
        "description": "Create task routes",
        "priority": "High",
        "status": "Pending",
        "due_date": "2026-07-01",
    }
    payload.update(overrides)
    return client.post("/api/tasks", headers=auth_headers, json=payload)


def test_create_task(client, auth_headers):
    response = create_task(client, auth_headers)

    assert response.status_code == 201
    assert response.get_json()["title"] == "Build API"


def test_list_tasks_with_filters(client, auth_headers):
    create_task(client, auth_headers, priority="High")
    create_task(client, auth_headers, title="Write docs", priority="Low")

    response = client.get("/api/tasks?priority=high", headers=auth_headers)

    assert response.status_code == 200
    assert response.get_json()["total"] == 1


def test_update_task(client, auth_headers):
    task = create_task(client, auth_headers).get_json()

    response = client.put(
        f"/api/tasks/{task['id']}",
        headers=auth_headers,
        json={"status": "Completed"},
    )

    assert response.status_code == 200
    assert response.get_json()["status"] == "Completed"


def test_delete_task(client, auth_headers):
    task = create_task(client, auth_headers).get_json()

    response = client.delete(f"/api/tasks/{task['id']}", headers=auth_headers)

    assert response.status_code == 200
    assert client.get("/api/tasks", headers=auth_headers).get_json()["total"] == 0


def test_search_tasks(client, auth_headers):
    create_task(client, auth_headers, title="Meeting notes")
    create_task(client, auth_headers, title="Build dashboard")

    response = client.get("/api/tasks/search?q=meeting", headers=auth_headers)

    assert response.status_code == 200
    assert len(response.get_json()) == 1


def test_dashboard_metrics(client, auth_headers):
    create_task(client, auth_headers, status="Completed", priority="High")
    create_task(client, auth_headers, status="Pending", priority="Low")

    response = client.get("/api/dashboard", headers=auth_headers)

    assert response.status_code == 200
    assert response.get_json()["total_tasks"] == 2
    assert response.get_json()["completion_rate"] == 50

