"""Pydantic v2 request and response schemas for Quill."""

from __future__ import annotations

from typing import Any, Optional
from pydantic import BaseModel, Field, field_validator


def _non_blank(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    stripped = value.strip()
    if not stripped:
        raise ValueError("Field cannot be blank or whitespace-only.")
    return stripped


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=120)
    password: str = Field(..., min_length=1, max_length=256)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=128)


class ConversationCreate(BaseModel):
    title: str = Field(default="New Conversation", max_length=120)


class ConversationRename(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)

    @field_validator("title")
    @classmethod
    def check_title(cls, v: str) -> str:
        return _non_blank(v)  # type: ignore[return-value]


class ChatQueryRequest(BaseModel):
    previous_faq_id: Optional[str] = Field(default=None, max_length=150)
    previous_question: Optional[str] = Field(default=None, max_length=2000)
    conversation_id: Optional[str] = None
    question: str = Field(..., min_length=1, max_length=2000)
    threshold: Optional[float] = Field(default=None, ge=0.4, le=0.98)

    @field_validator("question")
    @classmethod
    def check_question(cls, v: str) -> str:
        return _non_blank(v)  # type: ignore[return-value]


class FeedbackRequest(BaseModel):
    feedback: Optional[str] = Field(default=None, pattern="^(up|down)$")
    note: Optional[str] = Field(default=None, max_length=500)


class FAQCreate(BaseModel):
    id: Optional[str] = None
    category: str = Field(..., min_length=1, max_length=80)
    question: str = Field(..., min_length=3, max_length=500)
    answer: str = Field(..., min_length=3, max_length=8000)
    keywords: list[str] = Field(default_factory=list)
    variations: list[str] = Field(default_factory=list)
    source: str = Field(default="Administrator Verified Knowledge Base", max_length=200)
    is_demo: bool = False
    is_verified: bool = True
    language: str = Field(default="en", max_length=12)


class FAQUpdate(BaseModel):
    category: Optional[str] = Field(default=None, min_length=1, max_length=80)
    question: Optional[str] = Field(default=None, min_length=3, max_length=500)
    answer: Optional[str] = Field(default=None, min_length=3, max_length=8000)
    keywords: Optional[list[str]] = None
    variations: Optional[list[str]] = None
    source: Optional[str] = Field(default=None, max_length=200)
    is_demo: Optional[bool] = None
    is_verified: Optional[bool] = None
    language: Optional[str] = Field(default=None, max_length=12)


class CategoryUpsert(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    description: str = Field(default="", max_length=300)
    color: str = Field(default="#0F766E", max_length=24)
    icon: str = Field(default="Folder", max_length=40)
    display_order: int = 50


class CategoryRename(BaseModel):
    new_name: str = Field(..., min_length=1, max_length=80)
    description: Optional[str] = Field(default=None, max_length=300)
    color: Optional[str] = Field(default=None, max_length=24)


class GapConvertRequest(BaseModel):
    gap_ids: list[str] = Field(..., min_length=1)
    category: str = Field(..., min_length=1, max_length=80)
    question: str = Field(..., min_length=3, max_length=500)
    answer: str = Field(..., min_length=3, max_length=8000)
    keywords: list[str] = Field(default_factory=list)
    variations: list[str] = Field(default_factory=list)
    source: str = Field(default="Administrator Curated from Knowledge Gap", max_length=200)


class SettingsUpdate(BaseModel):
    similarity_threshold: Optional[float] = Field(default=None, ge=0.4, le=0.98)
    top_k_results: Optional[int] = Field(default=None, ge=1, le=15)
    enable_spellcheck: Optional[bool] = None
    enable_abbreviations: Optional[bool] = None
    enable_multilingual: Optional[bool] = None
    organization_name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    assistant_name: Optional[str] = Field(default=None, min_length=1, max_length=60)


class PlaygroundTestRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    threshold: float = Field(default=0.80, ge=0.4, le=0.98)
    top_k: int = Field(default=5, ge=1, le=15)
    enable_spellcheck: bool = True
    enable_abbreviations: bool = True

    @field_validator("query")
    @classmethod
    def check_query(cls, v: str) -> str:
        return _non_blank(v)  # type: ignore[return-value]


class EvalCaseCreate(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    expected_faq_id: Optional[str] = None
    should_match: bool = True
    language: str = "en"
    tag: str = "custom"


class EvalRunRequest(BaseModel):
    threshold: Optional[float] = Field(default=None, ge=0.4, le=0.98)


class BulkImportJSONRequest(BaseModel):
    faqs: list[dict[str, Any]]
    replace_existing: bool = False


class PackLoadRequest(BaseModel):
    pack_id: str
