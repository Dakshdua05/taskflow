def test_create_and_list_project(client, auth_headers):
    response = client.post(
        "/api/projects",
        headers=auth_headers,
        json={"name": "Internship Prep", "description": "Portfolio tasks"},
    )

    assert response.status_code == 201
    assert response.get_json()["name"] == "Internship Prep"

    list_response = client.get("/api/projects", headers=auth_headers)

    assert list_response.status_code == 200
    assert len(list_response.get_json()) == 1


def test_update_project(client, auth_headers):
    project = client.post(
        "/api/projects",
        headers=auth_headers,
        json={"name": "Old"},
    ).get_json()

    response = client.put(
        f"/api/projects/{project['id']}",
        headers=auth_headers,
        json={"name": "New"},
    )

    assert response.status_code == 200
    assert response.get_json()["name"] == "New"


def test_delete_project(client, auth_headers):
    project = client.post(
        "/api/projects",
        headers=auth_headers,
        json={"name": "Temporary"},
    ).get_json()

    response = client.delete(f"/api/projects/{project['id']}", headers=auth_headers)

    assert response.status_code == 200
    assert client.get("/api/projects", headers=auth_headers).get_json() == []

