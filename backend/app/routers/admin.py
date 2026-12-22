"""Administrator auth, Knowledge Gap Detection, Analytics, and Settings routes."""

from __future__ import annotations

import time
from collections import defaultdict
from typing import Optional
from fastapi import APIRouter, Body, Depends, HTTPException, Query, Request, status

from app.core.security import create_access_token, require_admin, verify_password
from app.schemas import (
    ChangePasswordRequest,
    GapConvertRequest,
    LoginRequest,
    SettingsUpdate,
)
from app.services.runtime import get_runtime

router = APIRouter()
_FAILED_LOGINS: dict[str, list[float]] = defaultdict(list)
_MAX_LOGIN_FAILS_PER_MIN = 15


# ------------------------------------------------------------------
# Authentication
# ------------------------------------------------------------------
@router.post("/api/auth/login")
def admin_login(payload: LoginRequest, request: Request):
    client_host = request.client.host if request.client else "local"
    rate_key = f"{client_host}:{payload.username.strip()}"
    now = time.time()
    recent = [t for t in _FAILED_LOGINS[rate_key] if now - t < 60.0]
    _FAILED_LOGINS[rate_key] = recent
    if len(recent) >= _MAX_LOGIN_FAILS_PER_MIN:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Wait 60 seconds and try again.",
        )

    rt = get_runtime()
    user = rt.db.get_admin_user(payload.username.strip())
    if not user or not verify_password(payload.password, user["password_hash"]):
        _FAILED_LOGINS[rate_key].append(now)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid administrator username or password.",
        )
    _FAILED_LOGINS.pop(rate_key, None)
    token = create_access_token(username=user["username"], role=user["role"])
    return {
        "access_token": token,
        "token_type": "bearer",
        "username": user["username"],
        "role": user["role"],
    }


@router.get("/api/auth/me")
def admin_me(admin: dict = Depends(require_admin)):
    return {"username": admin["sub"], "role": admin["role"], "exp": admin["exp"]}


@router.post("/api/auth/change-password")
def admin_change_password(payload: ChangePasswordRequest, admin: dict = Depends(require_admin)):
    rt = get_runtime()
    user = rt.db.get_admin_user(admin["sub"])
    if not user or not verify_password(payload.current_password, user["password_hash"]):
        raise HTTPException(status_code=400, detail="Current password is incorrect.")
    rt.db.update_admin_password(admin["sub"], payload.new_password)
    return {"updated": True}


# ------------------------------------------------------------------
# Knowledge Gap Detection
# ------------------------------------------------------------------
@router.get("/api/admin/gaps")
def admin_list_gaps(
    status: str = Query(default="open"),
    cluster_threshold: float = Query(default=0.83, ge=0.5, le=0.98),
    _admin: dict = Depends(require_admin),
):
    rt = get_runtime()
    items = rt.db.list_unanswered_questions(status_filter=status, include_embedding=True)
    clusters = rt.engine.cluster_unanswered_questions(items, similarity_threshold=cluster_threshold)
    clean_items = [{k: v for k, v in item.items() if k != "embedding"} for item in items]
    return {
        "items": clean_items,
        "clusters": clusters,
        "counts": {
            "open": len(rt.db.list_unanswered_questions("open")),
            "resolved": len(rt.db.list_unanswered_questions("resolved")),
            "dismissed": len(rt.db.list_unanswered_questions("dismissed")),
        },
    }


@router.post("/api/admin/gaps/convert")
def admin_convert_gaps_to_faq(payload: GapConvertRequest, _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    all_open = {g["id"]: g for g in rt.db.list_unanswered_questions("all")}
    variations = list(dict.fromkeys([v.strip() for v in payload.variations if v.strip()]))
    # Automatically include unique gap phrasings as alternative variations
    for gid in payload.gap_ids:
        g = all_open.get(gid)
        if g and g["question"].strip().lower() != payload.question.strip().lower():
            if g["question"].strip() not in variations:
                variations.append(g["question"].strip())

    faq = rt.db.create_faq(
        {
            "category": payload.category,
            "question": payload.question,
            "answer": payload.answer,
            "keywords": payload.keywords,
            "variations": variations,
            "source": payload.source,
            "is_demo": False,
            "is_verified": True,
        }
    )
    resolved_count = rt.db.resolve_unanswered_questions(
        gap_ids=payload.gap_ids,
        status_value="resolved",
        resolved_faq_id=faq["id"],
    )
    index_stats = rt.sync_index(force_recompute=False)
    return {
        "faq": faq,
        "resolved_count": resolved_count,
        "index_stats": index_stats,
    }


@router.post("/api/admin/gaps/dismiss")
def admin_dismiss_gaps(gap_ids: list[str] = Body(..., embed=True), _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    count = rt.db.resolve_unanswered_questions(gap_ids=gap_ids, status_value="dismissed")
    return {"dismissed_count": count}


@router.delete("/api/admin/gaps/{gap_id}")
def admin_delete_gap(gap_id: str, _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    if not rt.db.delete_unanswered_question(gap_id):
        raise HTTPException(status_code=404, detail="Knowledge gap record not found.")
    return {"deleted": True, "id": gap_id}


# ------------------------------------------------------------------
# AI Analytics Dashboard (100% real data)
# ------------------------------------------------------------------
@router.get("/api/admin/analytics")
def admin_get_analytics(
    days: int = Query(default=30, ge=0, le=3650),
    _admin: dict = Depends(require_admin),
):
    rt = get_runtime()
    return {
        "days": days,
        "analytics": rt.db.get_analytics(days=days),
    }


# ------------------------------------------------------------------
# Settings (Admin)
# ------------------------------------------------------------------
@router.get("/api/admin/settings")
def admin_get_settings(_admin: dict = Depends(require_admin)):
    rt = get_runtime()
    return {
        "settings": rt.db.get_settings(),
        "index_stats": rt.last_index_stats,
    }


@router.put("/api/admin/settings")
def admin_update_settings(payload: SettingsUpdate, _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    updates = {k: v for k, v in payload.model_dump().items() if v is not None}
    updated = rt.db.update_settings(updates)
    return {"settings": updated}
