import os
import tempfile
import asyncio
from types import SimpleNamespace

import fitz
import pytest
from fastapi import UploadFile
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ["DATABASE_URL"] = "sqlite://"

from app.database import Base, get_db
from app.main import app
from app.models import Document, User

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def override_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_db
client = TestClient(app)


def create_pdf_bytes(text: str) -> bytes:
    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((72, 72), text)
    content = pdf.tobytes()
    pdf.close()
    return content


@pytest.fixture(autouse=True)
def clean_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_health_reports_database_failure(monkeypatch):
    from sqlalchemy.exc import SQLAlchemyError

    def broken_db():
        class BrokenSession:
            def execute(self, *_args, **_kwargs):
                raise SQLAlchemyError("database unavailable")

        yield BrokenSession()

    monkeypatch.setitem(app.dependency_overrides, get_db, broken_db)
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["detail"] == "Database is unavailable"


def test_register_login_and_me():
    register = client.post("/api/auth/register", json={
        "name": "Test User",
        "email": "test@example.com",
        "password": "password123",
    })
    assert register.status_code == 201
    token = register.json()["access_token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "test@example.com"

    login = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "password123",
    })
    assert login.status_code == 200


def test_registration_supports_long_passwords_and_duplicate_email():
    password = "a" * 100
    first = client.post("/api/auth/register", json={
        "name": "Long Password User",
        "email": "long-password@example.com",
        "password": password,
    })
    assert first.status_code == 201
    login = client.post("/api/auth/login", json={
        "email": "long-password@example.com",
        "password": password,
    })
    assert login.status_code == 200

    duplicate = client.post("/api/auth/register", json={
        "name": "Duplicate User",
        "email": "long-password@example.com",
        "password": password,
    })
    assert duplicate.status_code == 409


def test_auth_required():
    response = client.get("/api/documents/")
    assert response.status_code in (401, 403)


def test_pdf_text_extraction():
    from app.services.pdf_processor import extract_pdf

    with tempfile.TemporaryDirectory() as temp_dir:
        pdf_path = os.path.join(temp_dir, "test.pdf")
        pdf = fitz.open()
        page = pdf.new_page()
        page.insert_text((72, 72), "IntelliDocs is a grounded document assistant.")
        pdf.save(pdf_path)
        pdf.close()
        extracted = extract_pdf(pdf_path)
    assert extracted.page_count == 1
    assert "grounded document assistant" in extracted.text


def test_upload_reader_rejects_oversize_without_reading_unbounded_content():
    from app.utils.file_validation import read_upload_limited

    class OversizedUpload:
        def __init__(self):
            self.remaining = 1024 * 1024 + 100
            self.bytes_read = 0

        async def read(self, size):
            chunk_size = min(size, self.remaining)
            self.remaining -= chunk_size
            self.bytes_read += chunk_size
            return b"x" * chunk_size

    upload = OversizedUpload()
    with pytest.raises(ValueError, match="exceeds the 1 MB upload limit"):
        asyncio.run(read_upload_limited(upload, 1))
    assert upload.bytes_read == 1024 * 1024 + 1


def test_upload_document_creates_processed_user_document(monkeypatch, tmp_path):
    from app.routers import documents as document_router

    user = client.post("/api/auth/register", json={
        "name": "Upload User",
        "email": "upload@example.com",
        "password": "password123",
    }).json()
    monkeypatch.setattr(
        document_router,
        "get_settings",
        lambda: SimpleNamespace(max_upload_size_mb=1, upload_directory=str(tmp_path)),
    )
    monkeypatch.setattr(document_router, "index_document", lambda _id, _user_id, chunks: len(chunks))

    response = client.post(
        "/api/documents/upload",
        files={"file": ("sample.pdf", create_pdf_bytes("Extractable upload test content."), "application/pdf")},
        headers={"Authorization": f"Bearer {user['access_token']}"},
    )

    assert response.status_code == 201
    assert response.json()["processing_status"] == "ready"
    assert response.json()["page_count"] == 1
    history = client.get(
        "/api/documents/",
        headers={"Authorization": f"Bearer {user['access_token']}"},
    )
    assert [item["id"] for item in history.json()] == [response.json()["id"]]


def test_summary_endpoint_extracts_pdf_text_and_returns_summary(monkeypatch, tmp_path):
    from app.routers import summary as summary_router

    user = client.post("/api/auth/register", json={
        "name": "Summary User",
        "email": "summary@example.com",
        "password": "password123",
    }).json()
    db = TestingSessionLocal()
    owner = db.query(User).filter_by(email="summary@example.com").one()
    pdf_path = tmp_path / "summary.pdf"
    pdf_path.write_bytes(create_pdf_bytes("Summary source text for an API integration check."))
    document = Document(
        user_id=owner.id,
        filename="summary.pdf",
        file_path=str(pdf_path),
        file_size=pdf_path.stat().st_size,
        page_count=1,
        word_count=8,
        processing_status="ready",
    )
    db.add(document)
    db.commit()
    document_id = document.id
    db.close()
    prompts = []
    summary = {
        "overview": "Summary overview",
        "main_topic": "Testing",
        "important_points": [],
        "key_findings": [],
        "conclusions": [],
    }

    def fake_summary(text, mode):
        prompts.append((text, mode))
        return summary

    monkeypatch.setattr(summary_router, "generate_summary", fake_summary)
    response = client.post(
        f"/api/documents/{document_id}/summary",
        json={"mode": "detailed"},
        headers={"Authorization": f"Bearer {user['access_token']}"},
    )

    assert response.status_code == 200
    assert response.json()["summary"] == summary
    assert prompts[0][1] == "detailed"
    assert "Summary source text" in prompts[0][0]


def test_comparison_endpoint_extracts_both_owned_pdf_documents(monkeypatch, tmp_path):
    from app.routers import comparison as comparison_router

    user = client.post("/api/auth/register", json={
        "name": "Compare User",
        "email": "compare@example.com",
        "password": "password123",
    }).json()
    db = TestingSessionLocal()
    owner = db.query(User).filter_by(email="compare@example.com").one()
    ids = []
    for filename, text in (("first.pdf", "First PDF source."), ("second.pdf", "Second PDF source.")):
        pdf_path = tmp_path / filename
        pdf_path.write_bytes(create_pdf_bytes(text))
        document = Document(
            user_id=owner.id,
            filename=filename,
            file_path=str(pdf_path),
            file_size=pdf_path.stat().st_size,
            page_count=1,
            word_count=3,
            processing_status="ready",
        )
        db.add(document)
        db.flush()
        ids.append(document.id)
    db.commit()
    db.close()
    received_text = []
    report = {
        "overview": "Compared",
        "similarities": [],
        "differences": [],
        "changed_information": [],
        "missing_or_additional": [],
        "important_changes": [],
        "conclusion": "Complete",
    }
    monkeypatch.setattr(
        comparison_router,
        "compare_documents",
        lambda first, second: received_text.extend((first, second)) or report,
    )

    response = client.post(
        "/api/compare",
        json={"first_document_id": ids[0], "second_document_id": ids[1]},
        headers={"Authorization": f"Bearer {user['access_token']}"},
    )

    assert response.status_code == 200
    assert response.json()["report"] == report
    assert "First PDF source." in received_text[0]
    assert "Second PDF source." in received_text[1]


def test_chat_endpoint_persists_messages_and_source_references(monkeypatch):
    from app.routers import chat as chat_router

    user = client.post("/api/auth/register", json={
        "name": "Chat History User",
        "email": "chat-history@example.com",
        "password": "password123",
    }).json()
    db = TestingSessionLocal()
    owner = db.query(User).filter_by(email="chat-history@example.com").one()
    document = Document(
        user_id=owner.id,
        filename="chat.pdf",
        file_path="chat.pdf",
        file_size=10,
        page_count=1,
        word_count=2,
        processing_status="ready",
    )
    db.add(document)
    db.commit()
    document_id = document.id
    db.close()
    references = [{"page": 3, "excerpt": "Relevant supporting excerpt."}]
    monkeypatch.setattr(
        chat_router,
        "answer_question",
        lambda *_: ("Answer grounded in the document.", references),
    )
    headers = {"Authorization": f"Bearer {user['access_token']}"}

    response = client.post(
        f"/api/documents/{document_id}/chat",
        json={"question": "What does this document say?"},
        headers=headers,
    )
    conversation_id = response.json()["conversation_id"]
    saved = client.get(f"/api/conversations/{conversation_id}", headers=headers)

    assert response.status_code == 200
    assert saved.status_code == 200
    assert [message["role"] for message in saved.json()["messages"]] == ["user", "assistant"]
    assert saved.json()["messages"][1]["source_references"] == references
    assert client.delete(f"/api/conversations/{conversation_id}", headers=headers).status_code == 204


def test_vector_store_failure_is_not_reported_as_no_results(monkeypatch):
    from app.services import vector_store

    class BrokenCollection:
        def count(self):
            raise RuntimeError("storage unavailable")

    monkeypatch.setattr(vector_store, "_get_collection", lambda *_: (None, BrokenCollection()))
    with pytest.raises(vector_store.VectorStoreError):
        vector_store.search_document(1, 1, "question")


def test_rag_does_not_call_gemini_without_retrieved_sources(monkeypatch):
    from app.services import rag_service

    monkeypatch.setattr(rag_service, "search_document", lambda *_: [])
    monkeypatch.setattr(
        rag_service,
        "generate_text",
        lambda *_: pytest.fail("Gemini must not answer without retrieved sources"),
    )

    answer, references = rag_service.answer_question(1, 1, "question")

    assert "could not find relevant information" in answer
    assert references == []


def test_rag_references_use_retrieved_page_numbers(monkeypatch):
    from app.services import rag_service

    hit = {
        "page": 12,
        "text": "Revenue grew 18% year-over-year.",
        "chunk_id": "p12-c0",
        "similarity": 0.8,
    }
    prompts = []
    monkeypatch.setattr(rag_service, "search_document", lambda *_: [hit])
    monkeypatch.setattr(rag_service, "generate_text", lambda prompt: prompts.append(prompt) or "Revenue grew.")

    answer, references = rag_service.answer_question(1, 1, "How did revenue change?")

    assert answer == "Revenue grew."
    assert "[Source: Page 12]" in prompts[0]
    assert references == [{"page": 12, "excerpt": hit["text"]}]


def test_chat_rejects_documents_with_failed_indexing():
    user_response = client.post("/api/auth/register", json={
        "name": "Chat User",
        "email": "chat@example.com",
        "password": "password123",
    }).json()
    db = TestingSessionLocal()
    user = db.query(User).filter_by(email="chat@example.com").one()
    document = Document(
        user_id=user.id,
        filename="unindexed.pdf",
        file_path="unindexed.pdf",
        file_size=10,
        page_count=1,
        word_count=1,
        processing_status="error",
    )
    db.add(document)
    db.commit()
    document_id = document.id
    db.close()

    response = client.post(
        f"/api/documents/{document_id}/chat",
        json={"question": "What is in this document?"},
        headers={"Authorization": f"Bearer {user_response['access_token']}"},
    )

    assert response.status_code == 503


def test_document_deletion_removes_file_and_database_record(monkeypatch):
    from app.routers import documents as document_router

    user_response = client.post("/api/auth/register", json={
        "name": "Delete User",
        "email": "delete@example.com",
        "password": "password123",
    }).json()
    db = TestingSessionLocal()
    user = db.query(User).filter_by(email="delete@example.com").one()
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as temp:
        file_path = temp.name
    document = Document(
        user_id=user.id,
        filename="remove.pdf",
        file_path=file_path,
        file_size=10,
        page_count=1,
        word_count=1,
    )
    db.add(document)
    db.commit()
    document_id = document.id
    db.close()
    monkeypatch.setattr(document_router, "delete_document_vectors", lambda *_: None)

    response = client.delete(
        f"/api/documents/{document_id}",
        headers={"Authorization": f"Bearer {user_response['access_token']}"},
    )

    assert response.status_code == 204
    assert not os.path.exists(file_path)
    db = TestingSessionLocal()
    assert db.get(Document, document_id) is None
    db.close()


def test_comparison_service_sends_both_document_texts(monkeypatch):
    from app.services import comparison_service

    report = {
        "overview": "Both documents discuss the same topic.",
        "similarities": ["Both discuss the same topic."],
        "differences": [],
        "changed_information": [],
        "missing_or_additional": [],
        "important_changes": [],
        "conclusion": "No major differences were identified.",
    }
    prompts = []
    monkeypatch.setattr(comparison_service, "generate_json", lambda prompt: prompts.append(prompt) or report)

    result = comparison_service.compare_documents("First source text", "Second source text")

    assert result == report
    assert "First source text" in prompts[0]
    assert "Second source text" in prompts[0]


def test_ai_services_reject_malformed_structured_responses(monkeypatch):
    from app.services import comparison_service, summary_service
    from app.services.gemini_service import GeminiError

    monkeypatch.setattr(summary_service, "generate_json", lambda _prompt: {
        "overview": "Summary",
        "main_topic": "Topic",
        "important_points": "not a list",
        "key_findings": [],
        "conclusions": [],
    })
    with pytest.raises(GeminiError, match="invalid summary structure"):
        summary_service.generate_summary("Document")

    monkeypatch.setattr(comparison_service, "generate_json", lambda _prompt: {
        "overview": "Comparison",
        "similarities": [],
        "differences": [],
        "changed_information": [],
        "missing_or_additional": [],
        "important_changes": [],
        "conclusion": ["not a string"],
    })
    with pytest.raises(GeminiError, match="invalid comparison structure"):
        comparison_service.compare_documents("First", "Second")


def test_documents_are_not_accessible_to_other_users():
    client.post("/api/auth/register", json={
        "name": "Owner User",
        "email": "owner@example.com",
        "password": "password123",
    }).json()
    outsider = client.post("/api/auth/register", json={
        "name": "Other User",
        "email": "other@example.com",
        "password": "password123",
    }).json()
    db = TestingSessionLocal()
    owner_user = db.query(User).filter_by(email="owner@example.com").one()
    document = Document(
        user_id=owner_user.id,
        filename="private.pdf",
        file_path="private.pdf",
        file_size=10,
        page_count=1,
        word_count=1,
    )
    db.add(document)
    db.commit()
    document_id = document.id
    db.close()

    headers = {"Authorization": f"Bearer {outsider['access_token']}"}
    assert client.get(f"/api/documents/{document_id}", headers=headers).status_code == 404
    assert client.delete(f"/api/documents/{document_id}", headers=headers).status_code == 404
