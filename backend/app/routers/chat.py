"""Chat workspace, conversation history, feedback, landing demo, and health endpoints."""

from __future__ import annotations

from typing import Optional
from fastapi import APIRouter, HTTPException, Query

from app.schemas import (
    ChatQueryRequest,
    ConversationCreate,
    ConversationRename,
    FeedbackRequest,
)
from app.services.qa_service import execute_qa
from app.services.runtime import get_runtime

router = APIRouter()


@router.get("/api/health")
def health_check():
    rt = get_runtime()
    faqs = rt.db.list_faqs()
    return {
        "status": "ok",
        "model_name": rt.engine.model_name,
        "embedding_dim": rt.engine.model_dim,
        "faq_count": len(faqs),
        "index_stats": rt.last_index_stats,
    }


@router.get("/api/settings/public")
def get_public_settings():
    rt = get_runtime()
    s = rt.db.get_settings()
    return {
        "assistant_name": s["assistant_name"],
        "organization_name": s["organization_name"],
        "similarity_threshold": s["similarity_threshold"],
        "enable_multilingual": s["enable_multilingual"],
        "active_pack": s["active_pack"],
        "supported_languages": [
            {"code": "en", "label": "English"},
            {"code": "hi", "label": "Hindi (हिन्दी)"},
            {"code": "gu", "label": "Gujarati (ગુજરાતી)"},
        ],
    }


@router.post("/api/demo/query")
def demo_query(payload: ChatQueryRequest):
    """Run live semantic retrieval for the landing page interactive demo without logging analytics."""
    rt = get_runtime()
    out = execute_qa(
        rt,
        question=payload.question,
        threshold_override=payload.threshold,
        persist_telemetry=False,
        previous_faq_id=payload.previous_faq_id,
        previous_questions=[payload.previous_question] if payload.previous_question else [],

    )
    return {
        "query": payload.question,
        "answer": out["content"],
        "matched": out["matched"],
        "intelligence": out["intelligence"],
    }


@router.get("/api/conversations")
def list_conversations(search: Optional[str] = Query(default=None)):
    rt = get_runtime()
    return {"conversations": rt.db.list_conversations(search=search)}


@router.post("/api/conversations")
def create_conversation(payload: ConversationCreate):
    rt = get_runtime()
    conv = rt.db.create_conversation(title=payload.title)
    return {"conversation": conv}


@router.get("/api/conversations/{conv_id}")
def get_conversation(conv_id: str):
    rt = get_runtime()
    conv = rt.db.get_conversation(conv_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return {"conversation": conv}


@router.patch("/api/conversations/{conv_id}")
def rename_conversation(conv_id: str, payload: ConversationRename):
    rt = get_runtime()
    conv = rt.db.rename_conversation(conv_id, payload.title)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return {"conversation": conv}


@router.delete("/api/conversations/{conv_id}")
def delete_conversation(conv_id: str):
    rt = get_runtime()
    deleted = rt.db.delete_conversation(conv_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return {"deleted": True, "id": conv_id}


def conversation_context(messages: list[dict], before: str | None = None) -> dict:
    """Use only the immediately preceding topic, excluding later turns during regeneration."""
    if before:
        end = next((i for i, item in enumerate(messages) if item["id"] == before), 0)
        messages = messages[:end]
    if not messages or messages[-1]["role"] != "assistant" or not messages[-1]["matched"]:
        return {}
    faq_id = messages[-1]["matched_faq_id"]
    questions = []
    for item in reversed(messages[-6:]):
        if item["role"] == "assistant" and item["matched_faq_id"] != faq_id:
            break
        if item["role"] == "user":
            questions.append(item["content"][:400])
    return {"previous_faq_id": faq_id, "previous_questions": questions[::-1]}


@router.post("/api/chat/query")
def chat_query(payload: ChatQueryRequest):
    """Process a user question, persist messages & intelligence metadata, and log telemetry."""
    rt = get_runtime()
    conv_id = payload.conversation_id
    if conv_id:
        conv = rt.db.get_conversation(conv_id)
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found.")
    else:
        title = payload.question.strip()[:56] or "New Conversation"
        conv = rt.db.create_conversation(title=title)
        conv_id = conv["id"]

    context = conversation_context(conv.get("messages", []))
    # A homepage answer can start a fresh chat. Existing chats always use their own history.
    if not payload.conversation_id and payload.previous_faq_id and payload.previous_question:
        context = {"previous_faq_id": payload.previous_faq_id, "previous_questions": [payload.previous_question]}

    user_msg = rt.db.add_message(
        conversation_id=conv_id,
        role="user",
        content=payload.question.strip(),
        auto_title_if_first=payload.question.strip(),
    )

    out = execute_qa(
        rt,
        question=payload.question.strip(),
        threshold_override=payload.threshold,
        conversation_id=conv_id,
        persist_telemetry=True,
        **context,
    )
    sr = out["search_result"]
    best = sr["best_match"]
    matched = out["matched"]

    if context and not payload.conversation_id:
        out["intelligence"]["initial_context"] = context
    assistant_msg = rt.db.add_message(
        conversation_id=conv_id,
        role="assistant",
        content=out["content"],
        matched=matched,
        matched_faq_id=best["faq_id"] if matched and best else None,
        matched_faq_question=best["question"] if matched and best else None,
        matched_category=best["category"] if (matched and best) else None,
        knowledge_source=out["intelligence"]["knowledge_source"],
        semantic_score=best["semantic_score"] if best else 0.0,
        keyword_score=best["keyword_score"] if best else 0.0,
        hybrid_score=best["hybrid_score"] if best else 0.0,
        threshold_applied=sr["threshold_applied"],
        latency_ms=sr["latency_ms"],
        detected_language=sr["nlp_trace"].get("detected_language", "en"),
        intelligence=out["intelligence"],
    )

    rt.db.log_query(
        question=payload.question.strip(),
        matched=matched,
        faq_id=best["faq_id"] if (matched and best) else None,
        faq_question=best["question"] if (matched and best) else None,
        category=best["category"] if (matched and best) else None,
        semantic_score=best["semantic_score"] if best else 0.0,
        keyword_score=best["keyword_score"] if best else 0.0,
        hybrid_score=best["hybrid_score"] if best else 0.0,
        latency_ms=sr["latency_ms"],
        detected_language=sr["nlp_trace"].get("detected_language", "en"),
        message_id=assistant_msg["id"],
    )

    updated_conv = rt.db.get_conversation(conv_id)
    return {
        "conversation": updated_conv,
        "user_message": user_msg,
        "assistant_message": assistant_msg,
        "gap_logged": out["gap_record"] is not None,
    }


@router.post("/api/chat/messages/{msg_id}/regenerate")
def regenerate_message(msg_id: str, threshold: Optional[float] = Query(default=None, ge=0.4, le=0.98)):
    """Re-run semantic retrieval for the user question preceding an assistant response."""
    rt = get_runtime()
    target = rt.db.get_message(msg_id)
    if not target or target["role"] != "assistant":
        raise HTTPException(status_code=404, detail="Assistant message not found.")

    user_msg = rt.db.get_preceding_user_message(target["conversation_id"], msg_id)
    if not user_msg:
        raise HTTPException(status_code=400, detail="No preceding user question found to regenerate.")

    conversation = rt.db.get_conversation(target["conversation_id"])
    context = conversation_context(conversation["messages"], before=user_msg["id"])
    initial = (target.get("intelligence") or {}).get("initial_context")
    out = execute_qa(
        rt,
        question=user_msg["content"],
        **(context or initial or {}),
        threshold_override=threshold,
        conversation_id=target["conversation_id"],
        persist_telemetry=True,
    )
    sr = out["search_result"]
    best = sr["best_match"]
    matched = out["matched"]

    if initial:
        out["intelligence"]["initial_context"] = initial
    new_msg = rt.db.update_assistant_message(
        msg_id=msg_id,
        content=out["content"],
        matched=matched,
        matched_faq_id=best["faq_id"] if matched and best else None,
        matched_faq_question=best["question"] if matched and best else None,
        matched_category=best["category"] if (matched and best) else None,
        knowledge_source=out["intelligence"]["knowledge_source"],
        semantic_score=best["semantic_score"] if best else 0.0,
        keyword_score=best["keyword_score"] if best else 0.0,
        hybrid_score=best["hybrid_score"] if best else 0.0,
        threshold_applied=sr["threshold_applied"],
        latency_ms=sr["latency_ms"],
        detected_language=sr["nlp_trace"].get("detected_language", "en"),
        intelligence=out["intelligence"],
    )
    assert new_msg is not None

    rt.db.log_query(
        question=user_msg["content"],
        matched=matched,
        faq_id=best["faq_id"] if (matched and best) else None,
        faq_question=best["question"] if (matched and best) else None,
        category=best["category"] if (matched and best) else None,
        semantic_score=best["semantic_score"] if best else 0.0,
        keyword_score=best["keyword_score"] if best else 0.0,
        hybrid_score=best["hybrid_score"] if best else 0.0,
        latency_ms=sr["latency_ms"],
        detected_language=sr["nlp_trace"].get("detected_language", "en"),
        message_id=new_msg["id"],
    )

    updated_conv = rt.db.get_conversation(target["conversation_id"])
    return {
        "conversation": updated_conv,
        "assistant_message": new_msg,
    }


@router.post("/api/chat/messages/{msg_id}/feedback")
def submit_feedback(msg_id: str, payload: FeedbackRequest):
    rt = get_runtime()
    updated = rt.db.set_message_feedback(msg_id, payload.feedback, payload.note)
    if not updated:
        raise HTTPException(status_code=404, detail="Assistant message not found.")
    return {"message": updated}
