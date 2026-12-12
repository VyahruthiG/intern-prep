import pytest
from fastapi.testclient import TestClient

from main import app


def make_note(client, title="Shopping list", content="milk, bread"):
    response = client.post("/notes", json={"title": title, "content": content})
    assert response.status_code == 201
    return response.json()


def test_create_note(client):
    response = client.post(
        "/notes", json={"title": "Shopping list", "content": "milk, bread"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Shopping list"
    assert data["content"] == "milk, bread"
    assert data["created_at"] == data["updated_at"]


def test_list_notes_empty(client):
    response = client.get("/notes")
    assert response.status_code == 200
    assert response.json() == []


def test_list_notes_returns_created_notes(client):
    make_note(client, title="First")
    make_note(client, title="Second")
    response = client.get("/notes")
    assert response.status_code == 200
    titles = [note["title"] for note in response.json()]
    assert titles == ["First", "Second"]


def test_get_note(client):
    created = make_note(client)
    response = client.get(f"/notes/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_get_missing_note_returns_404(client):
    response = client.get("/notes/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Note 999 not found"}


def test_create_note_missing_title_returns_422(client):
    response = client.post("/notes", json={})
    assert response.status_code == 422
    error = response.json()["detail"][0]
    assert error["type"] == "missing"
    assert error["loc"] == ["body", "title"]


@pytest.mark.parametrize(
    "body",
    [
        {"title": ""},
        {"title": "   "},
        {"title": 123},
        {"title": "x" * 101},
    ],
)
def test_create_note_invalid_body_returns_422(client, body):
    response = client.post("/notes", json=body)
    assert response.status_code == 422
    assert client.get("/notes").json() == []


def test_update_note(client):
    created = make_note(client)
    response = client.put(
        f"/notes/{created['id']}",
        json={"title": "New title", "content": "New content"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New title"
    assert data["content"] == "New content"
    assert data["created_at"] == created["created_at"]
    assert data["updated_at"] >= created["updated_at"]
    assert client.get(f"/notes/{created['id']}").json()["title"] == "New title"


def test_update_missing_note_returns_404(client):
    response = client.put("/notes/999", json={"title": "Nope"})
    assert response.status_code == 404


def test_delete_note(client):
    created = make_note(client)
    response = client.delete(f"/notes/{created['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/notes/{created['id']}").status_code == 404
    assert client.get("/notes").json() == []


def test_delete_missing_note_returns_404(client):
    response = client.delete("/notes/999")
    assert response.status_code == 404


def test_notes_persist_after_restart(client):
    created = make_note(client, title="Keep me")
    with TestClient(app) as restarted:
        response = restarted.get(f"/notes/{created['id']}")
    assert response.status_code == 200
    assert response.json()["title"] == "Keep me"