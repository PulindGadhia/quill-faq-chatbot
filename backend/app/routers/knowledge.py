"""Knowledge Explorer (public) and Knowledge Management (admin) routes."""

from __future__ import annotations

import csv
import io
import json
from typing import Optional
from fastapi import APIRouter, Body, Depends, File, Form, HTTPException, Query, Response, UploadFile

from app.core.security import require_admin
from app.data.templates import KNOWLEDGE_PACKS
from app.schemas import (
    BulkImportJSONRequest,
    CategoryRename,
    CategoryUpsert,
    FAQCreate,
    FAQUpdate,
    PackLoadRequest,
)
from app.services.qa_service import format_assistant_answer
from app.services.runtime import get_runtime

router = APIRouter()


# ------------------------------------------------------------------
# Public Knowledge Explorer
# ------------------------------------------------------------------
@router.get("/api/explorer/overview")
def explorer_overview(
    category: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    semantic: bool = Query(default=False),
):
    rt = get_runtime()
    categories = rt.db.list_categories()

    if semantic and search and search.strip():
        sr = rt.engine.search(
            query=search.strip(),
            threshold=0.70,
            top_k=24,
            category_filter=category if (category and category.lower() != "all") else None,
        )
        matched_ids = [c["faq_id"] for c in sr["candidates"]]
        score_map = {c["faq_id"]: c for c in sr["candidates"]}
        all_by_id = {f["id"]: f for f in rt.db.list_faqs()}
        faqs = []
        for fid in matched_ids:
            if fid in all_by_id:
                item = dict(all_by_id[fid])
                item["search_semantic_score"] = score_map[fid]["semantic_score"]
                item["search_hybrid_score"] = score_map[fid]["hybrid_score"]
                faqs.append(item)
    else:
        faqs = rt.db.list_faqs(category=category, search=search)

    all_faqs = rt.db.list_faqs()
    popular = sorted(
        all_faqs,
        key=lambda f: (f["match_count"] * 2 + f["view_count"], f["id"]),
        reverse=True,
    )[:6]

    return {
        "categories": categories,
        "faqs": faqs,
        "popular_faqs": popular,
        "total_faqs": len(all_faqs),
    }


@router.get("/api/explorer/faqs/{faq_id}")
def explorer_faq_detail(faq_id: str):
    rt = get_runtime()
    faq = rt.db.get_faq(faq_id)
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found.")
    rt.db.increment_faq_view(faq_id)
    faq["view_count"] += 1

    # Compute live semantically related FAQs
    sr = rt.engine.search(query=faq["question"], threshold=0.65, top_k=6)
    related = [
        {
            "id": c["faq_id"],
            "question": c["question"],
            "category": c["category"],
            "semantic_score": c["semantic_score"],
        }
        for c in sr["candidates"]
        if c["faq_id"] != faq_id
    ][:4]
    return {"faq": faq, "related_faqs": related}


# ------------------------------------------------------------------
# Admin Knowledge Management (Protected)
# ------------------------------------------------------------------
@router.get("/api/admin/faqs")
def admin_list_faqs(
    category: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    _admin: dict = Depends(require_admin),
):
    rt = get_runtime()
    return {
        "faqs": rt.db.list_faqs(category=category, search=search),
        "categories": rt.db.list_categories(),
        "index_stats": rt.last_index_stats,
        "packs": [
            {"id": p["id"], "name": p["name"], "description": p["description"], "count": len(p["faqs"])}
            for p in KNOWLEDGE_PACKS.values()
        ],
    }


@router.post("/api/admin/faqs")
def admin_create_faq(payload: FAQCreate, _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    faq = rt.db.create_faq(payload.model_dump())
    index_stats = rt.sync_index(force_recompute=False)
    return {"faq": faq, "index_stats": index_stats}


@router.put("/api/admin/faqs/{faq_id}")
def admin_update_faq(faq_id: str, payload: FAQUpdate, _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    updates = {k: v for k, v in payload.model_dump().items() if v is not None}
    faq = rt.db.update_faq(faq_id, updates)
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found.")
    index_stats = rt.sync_index(force_recompute=False)
    return {"faq": faq, "index_stats": index_stats}


@router.delete("/api/admin/faqs/{faq_id}")
def admin_delete_faq(faq_id: str, _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    deleted = rt.db.delete_faq(faq_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="FAQ not found.")
    index_stats = rt.sync_index(force_recompute=False)
    return {"deleted": True, "id": faq_id, "index_stats": index_stats}


@router.post("/api/admin/faqs/{faq_id}/preview")
def admin_preview_faq(
    faq_id: str,
    probe_query: Optional[str] = Body(default=None, embed=True),
    _admin: dict = Depends(require_admin),
):
    """Preview how the chatbot actually retrieves and formats a selected FAQ."""
    rt = get_runtime()
    faq = rt.db.get_faq(faq_id)
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found.")
    query_text = (probe_query or "").strip() or faq["question"]
    settings = rt.db.get_settings()
    sr = rt.engine.search(
        query=query_text,
        threshold=float(settings["similarity_threshold"]),
        top_k=int(settings["top_k_results"]),
        enable_spellcheck=bool(settings["enable_spellcheck"]),
        enable_abbreviations=bool(settings["enable_abbreviations"]),
    )
    content, intelligence = format_assistant_answer(sr, multilingual_enabled=bool(settings["enable_multilingual"]))
    return {
        "faq": faq,
        "probe_query": query_text,
        "answer": content,
        "matched": sr["matched"],
        "intelligence": intelligence,
    }


@router.post("/api/admin/categories")
def admin_upsert_category(payload: CategoryUpsert, _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    cat = rt.db.upsert_category(
        name=payload.name,
        description=payload.description,
        color=payload.color,
        icon=payload.icon,
        display_order=payload.display_order,
    )
    return {"category": cat, "categories": rt.db.list_categories()}


@router.put("/api/admin/categories/{name}")
def admin_rename_category(name: str, payload: CategoryRename, _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    ok = rt.db.rename_category(
        old_name=name,
        new_name=payload.new_name.strip(),
        description=payload.description,
        color=payload.color,
    )
    if not ok:
        raise HTTPException(status_code=404, detail="Category not found.")
    index_stats = rt.sync_index(force_recompute=False)
    return {"categories": rt.db.list_categories(), "index_stats": index_stats}


@router.delete("/api/admin/categories/{name}")
def admin_delete_category(
    name: str,
    fallback_category: Optional[str] = Query(default=None),
    _admin: dict = Depends(require_admin),
):
    rt = get_runtime()
    ok = rt.db.delete_category(name, fallback_category=fallback_category)
    if not ok:
        raise HTTPException(status_code=404, detail="Category not found.")
    index_stats = rt.sync_index(force_recompute=False)
    return {"deleted": True, "categories": rt.db.list_categories(), "index_stats": index_stats}


@router.post("/api/admin/faqs/import/json")
def admin_import_json(payload: BulkImportJSONRequest, _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    valid_records = [
        r for r in payload.faqs if isinstance(r, dict) and r.get("question") and r.get("answer")
    ]
    if not valid_records:
        raise HTTPException(status_code=400, detail="No valid FAQ records with 'question' and 'answer' found.")
    summary = rt.db.bulk_upsert_faqs(valid_records, replace_existing=payload.replace_existing)
    index_stats = rt.sync_index(force_recompute=False)
    return {"import_summary": summary, "index_stats": index_stats}


@router.post("/api/admin/faqs/import/csv")
async def admin_import_csv(
    file: Optional[UploadFile] = File(default=None),
    csv_text: Optional[str] = Form(default=None),
    replace_existing: bool = Form(default=False),
    _admin: dict = Depends(require_admin),
):
    rt = get_runtime()
    raw_text = csv_text
    if file is not None:
        raw_bytes = await file.read()
        raw_text = raw_bytes.decode("utf-8-sig", errors="replace")
    if not raw_text or not raw_text.strip():
        raise HTTPException(status_code=400, detail="Provide a non-empty CSV file or CSV text.")

    reader = csv.DictReader(io.StringIO(raw_text))
    records = []
    for row in reader:
        q = (row.get("question") or "").strip()
        a = (row.get("answer") or "").strip()
        if not q or not a:
            continue
        kw_raw = row.get("keywords") or ""
        var_raw = row.get("variations") or ""
        keywords = [k.strip() for k in kw_raw.split("|" if "|" in kw_raw else ",") if k.strip()]
        variations = [v.strip() for v in var_raw.split("|" if "|" in var_raw else ";") if v.strip()]
        records.append(
            {
                "id": (row.get("id") or "").strip() or None,
                "category": (row.get("category") or "General").strip(),
                "question": q,
                "answer": a,
                "keywords": keywords,
                "variations": variations,
                "source": (row.get("source") or "CSV Bulk Import").strip(),
                "is_demo": str(row.get("is_demo", "false")).lower() == "true",
                "is_verified": str(row.get("is_verified", "true")).lower() != "false",
            }
        )

    if not records:
        raise HTTPException(status_code=400, detail="No valid CSV rows containing 'question' and 'answer' columns.")

    summary = rt.db.bulk_upsert_faqs(records, replace_existing=replace_existing)
    index_stats = rt.sync_index(force_recompute=False)
    return {"import_summary": summary, "index_stats": index_stats}


@router.get("/api/admin/faqs/export")
def admin_export_faqs(format: str = Query(default="json"), _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    faqs = rt.db.list_faqs()
    if format.lower() == "csv":
        output = io.StringIO()
        writer = csv.DictWriter(
            output,
            fieldnames=["id", "category", "question", "answer", "keywords", "variations", "source", "is_demo", "is_verified"],
        )
        writer.writeheader()
        for f in faqs:
            writer.writerow(
                {
                    "id": f["id"],
                    "category": f["category"],
                    "question": f["question"],
                    "answer": f["answer"],
                    "keywords": "|".join(f["keywords"]),
                    "variations": "|".join(f["variations"]),
                    "source": f["source"],
                    "is_demo": f["is_demo"],
                    "is_verified": f["is_verified"],
                }
            )
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="askora_faqs_export.csv"'},
        )

    return Response(
        content=json.dumps({"faqs": faqs}, indent=2, ensure_ascii=False),
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="askora_faqs_export.json"'},
    )


@router.post("/api/admin/index/rebuild")
def admin_rebuild_index(_admin: dict = Depends(require_admin)):
    rt = get_runtime()
    stats = rt.sync_index(force_recompute=True)
    return {"index_stats": stats}


@router.post("/api/admin/packs/load")
def admin_load_pack(payload: PackLoadRequest, _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    try:
        res = rt.db.load_pack(payload.pack_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    index_stats = rt.sync_index(force_recompute=False)
    return {"loaded": res, "index_stats": index_stats}


@router.get("/api/admin/feedback")
def admin_list_feedback(filter: Optional[str] = Query(default=None), _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    entries = rt.db.list_feedback_entries(filter_type=filter)
    up_count = sum(1 for e in entries if e["feedback"] == "up")
    down_count = sum(1 for e in entries if e["feedback"] == "down")
    return {
        "entries": entries,
        "counts": {"up": up_count, "down": down_count, "total": len(entries)},
    }
