"""Tests for secure document upload and ownership."""

import pytest
from fastapi.testclient import TestClient

from app.core import upload
from app.core.upload import UploadValidationError, validate_upload
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'aura.db'}")
    with TestClient(app) as test_client:
        yield test_client


def test_validate_upload_accepts_allowed_types() -> None:
    assert validate_upload("notes.MD", b"# Title") == ".md"
    assert validate_upload("report.txt", b"hello") == ".txt"


@pytest.mark.parametrize(
    "filename,content",
    [
        ("script.exe", b"MZ"),
        ("../secret.txt", b"hello"),
        ("empty.txt", b""),
        ("binary.txt", b"a\x00b"),
    ],
)
def test_validate_upload_rejects_unsafe_files(filename: str, content: bytes) -> None:
    with pytest.raises(UploadValidationError):
        validate_upload(filename, content)


def test_validate_upload_rejects_oversize(monkeypatch) -> None:
    monkeypatch.setattr(upload, "MAX_UPLOAD_BYTES", 10)
    with pytest.raises(UploadValidationError, match="maximum size"):
        validate_upload("big.txt", b"x" * 11)


def test_upload_list_get_and_ownership(client, monkeypatch) -> None:
    response = client.post(
        "/api/v1/documents",
        files={"file": ("notes.txt", b"Evidence text", "text/plain")},
    )
    assert response.status_code == 201
    doc_id = response.json()["id"]
    assert response.json()["filename"] == "notes.txt"

    assert client.get("/api/v1/documents").json()[0]["id"] == doc_id
    assert client.get(f"/api/v1/documents/{doc_id}").status_code == 200

    monkeypatch.setenv("AURA_DEV_USER_ID", "44444444-4444-4444-8444-444444444444")
    assert client.get(f"/api/v1/documents/{doc_id}").status_code == 404
    assert client.get("/api/v1/documents").json() == []


def test_upload_rejects_disallowed_extension(client) -> None:
    response = client.post(
        "/api/v1/documents",
        files={"file": ("malware.exe", b"MZ", "application/octet-stream")},
    )
    assert response.status_code == 400
