import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Conversation, Document, Message, User
from app.schemas import ChatRequest
from app.services.gemini_service import GeminiError
from app.services.rag_service import answer_question
from app.services.vector_store import VectorStoreError

router = APIRouter(tags=["chat"])


@router.post("/api/documents/{document_id}/chat")
def chat(
    document_id: int,
    payload: ChatRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document = db.get(Document, document_id)
    if not document or document.user_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found")
    if document.processing_status != "ready":
        raise HTTPException(status_code=503, detail="Document indexing is not available for chat")

    conversation = None
    if payload.conversation_id:
        conversation = db.get(Conversation, payload.conversation_id)
        if not conversation or conversation.user_id != user.id or conversation.document_id != document_id:
            raise HTTPException(status_code=404, detail="Conversation not found")
    if not conversation:
        conversation = Conversation(user_id=user.id, document_id=document_id, title=payload.question[:80])
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    db.add(Message(conversation_id=conversation.id, role="user", content=payload.question))
    db.commit()
    try:
        answer, references = answer_question(document_id, user.id, payload.question)
    except GeminiError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except VectorStoreError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    db.add(Message(
        conversation_id=conversation.id,
        role="assistant",
        content=answer,
        source_references=json.dumps(references),
    ))
    db.commit()
    return {
        "conversation_id": conversation.id,
        "answer": answer,
        "source_references": references,
    }


@router.get("/api/documents/{document_id}/conversations")
def conversations(document_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    document = db.get(Document, document_id)
    if not document or document.user_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found")
    return db.query(Conversation).filter(
        Conversation.document_id == document_id,
        Conversation.user_id == user.id,
    ).order_by(Conversation.created_at.desc()).all()


@router.get("/api/conversations/{conversation_id}")
def conversation(conversation_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.get(Conversation, conversation_id)
    if not item or item.user_id != user.id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    result = {
        "id": item.id,
        "title": item.title,
        "created_at": item.created_at,
        "messages": [],
    }
    for message in item.messages:
        refs = json.loads(message.source_references) if message.source_references else []
        result["messages"].append({
            "id": message.id,
            "role": message.role,
            "content": message.content,
            "source_references": refs,
            "created_at": message.created_at,
        })
    return result


@router.delete("/api/conversations/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.get(Conversation, conversation_id)
    if not item or item.user_id != user.id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.delete(item)
    db.commit()
