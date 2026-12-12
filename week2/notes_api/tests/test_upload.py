import pytest

import config
from routers import uploads


@pytest.fixture
def upload_dir(tmp_path, monkeypatch):
    folder = tmp_path / "uploads"
    monkeypatch.setattr(config, "UPLOAD_DIR", str(folder))
    return folder


def test_upload_saves_file(client, upload_dir):
    response = client.post(
        "/upload", files={"file": ("hello.txt", b"hello upload", "text/plain")}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["filename"] == "hello.txt"
    assert data["size"] == 12
    assert (upload_dir / data["saved_as"]).read_bytes() == b"hello upload"


def test_upload_unsafe_name_stays_inside_folder(client, upload_dir):
    response = client.post(
        "/upload", files={"file": ("../../evil.txt", b"x", "text/plain")}
    )
    assert response.status_code == 201
    saved_as = response.json()["saved_as"]
    assert ".." not in saved_as
    assert "/" not in saved_as
    assert (upload_dir / saved_as).exists()


def test_upload_without_file_returns_422(client, upload_dir):
    response = client.post("/upload")
    assert response.status_code == 422


def test_upload_too_large_returns_413(client, upload_dir, monkeypatch):
    monkeypatch.setattr(uploads, "MAX_BYTES", 10)
    response = client.post(
        "/upload", files={"file": ("big.txt", b"x" * 20, "text/plain")}
    )
    assert response.status_code == 413
    assert list(upload_dir.iterdir()) == []