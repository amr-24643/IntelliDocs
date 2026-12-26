from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime

    model_config = {"from_attributes": True}


class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_size: int
    page_count: int
    word_count: int
    processing_status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class SummaryRequest(BaseModel):
    mode: Literal["short", "detailed"] = "short"


class SourceReference(BaseModel):
    page: int
    excerpt: str


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=3000)
    conversation_id: int | None = None


class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    source_references: list[SourceReference] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class ConversationResponse(BaseModel):
    id: int
    title: str
    created_at: datetime
    messages: list[MessageResponse] = []

    model_config = {"from_attributes": True}


class ComparisonRequest(BaseModel):
    first_document_id: int
    second_document_id: int
