import logging
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Document, User
from app.schemas import DocumentResponse
from app.services.pdf_processor import extract_pdf
from app.services.text_chunker import chunk_pages
from app.services.vector_store import VectorStoreError, delete_document_vectors, index_document
from app.utils.file_validation import read_upload_limited, validate_pdf_upload

router = APIRouter(prefix="/api/documents", tags=["documents"])
logger = logging.getLogger(__name__)


@router.post("/upload", response_model=DocumentResponse, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    settings = get_settings()
    try:
        content = await read_upload_limited(file, settings.max_upload_size_mb)
        validate_pdf_upload(file.filename or "", content, settings.max_upload_size_mb)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    upload_dir = Path(settings.upload_directory)
    upload_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid.uuid4().hex}.pdf"
    file_path = upload_dir / safe_name
    file_path.write_bytes(content)

    try:
        extracted = extract_pdf(str(file_path))
    except Exception as exc:
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="Unable to read the uploaded PDF") from exc
    if extracted.page_count == 0 or extracted.word_count == 0:
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=422,
            detail="No extractable text was found. This may be a scanned PDF requiring OCR.",
        )

    document = Document(
        user_id=user.id,
        filename=file.filename or safe_name,
        file_path=str(file_path),
        file_size=len(content),
        page_count=extracted.page_count,
        word_count=extracted.word_count,
        processing_status="processing",
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    try:
        chunks = chunk_pages(extracted.pages)
        index_document(document.id, user.id, chunks)
        document.processing_status = "ready"
    except Exception:
        logger.exception("Failed to index uploaded document %s", document.id)
        document.processing_status = "error"
    db.commit()
    db.refresh(document)
    return document


@router.get("/", response_model=list[DocumentResponse])
def list_documents(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Document).filter(Document.user_id == user.id).order_by(Document.created_at.desc()).all()


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    document = db.get(Document, document_id)
    if not document or document.user_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    document = db.get(Document, document_id)
    if not document or document.user_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found")
    try:
        delete_document_vectors(document.id, user.id)
    except VectorStoreError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    try:
        Path(document.file_path).unlink(missing_ok=True)
    except OSError as exc:
        raise HTTPException(status_code=500, detail="Unable to remove the uploaded document file") from exc
    db.delete(document)
    db.commit()
    return None
