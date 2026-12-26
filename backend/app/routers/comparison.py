from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Document, User
from app.schemas import ComparisonRequest
from app.services.comparison_service import compare_documents
from app.services.gemini_service import GeminiError
from app.services.pdf_processor import extract_pdf

router = APIRouter(prefix="/api", tags=["comparison"])


@router.post("/compare")
async def compare(
    payload: ComparisonRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    first = db.get(Document, payload.first_document_id)
    second = db.get(Document, payload.second_document_id)
    if not first or not second or first.user_id != user.id or second.user_id != user.id:
        raise HTTPException(status_code=404, detail="One or both documents were not found")
    if first.id == second.id:
        raise HTTPException(status_code=400, detail="Choose two different documents")
    try:
        first_text = extract_pdf(first.file_path).text
        second_text = extract_pdf(second.file_path).text
        if not first_text or not second_text:
            raise HTTPException(status_code=422, detail="One or both PDFs contain no extractable text")
        report = compare_documents(first_text, second_text)
        return {
            "first_document": {"id": first.id, "filename": first.filename},
            "second_document": {"id": second.id, "filename": second.filename},
            "report": report,
        }
    except GeminiError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
