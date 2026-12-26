from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Document, User
from app.schemas import SummaryRequest
from app.services.gemini_service import GeminiError
from app.services.pdf_processor import extract_pdf
from app.services.summary_service import generate_summary

router = APIRouter(prefix="/api/documents", tags=["summaries"])


@router.post("/{document_id}/summary")
def summarize_document(
    document_id: int,
    payload: SummaryRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document = db.get(Document, document_id)
    if not document or document.user_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found")
    try:
        extracted = extract_pdf(document.file_path)
        summary = generate_summary(extracted.text, payload.mode)
        return {
            "document": {
                "id": document.id,
                "filename": document.filename,
                "page_count": document.page_count,
                "word_count": document.word_count,
            },
            "mode": payload.mode,
            "summary": summary,
        }
    except GeminiError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
