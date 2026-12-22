"""AI Testing Playground routes for side-by-side retrieval inspection and batch evaluation."""

from __future__ import annotations

import time
from fastapi import APIRouter, Depends, HTTPException

from app.core.security import require_admin
from app.schemas import EvalCaseCreate, EvalRunRequest, PlaygroundTestRequest
from app.services.runtime import get_runtime

router = APIRouter()


@router.post("/api/admin/playground/compare")
def playground_compare(payload: PlaygroundTestRequest, _admin: dict = Depends(require_admin)):
    """Compare hybrid, semantic-only, and keyword-only search results with full NLP trace."""
    rt = get_runtime()
    result = rt.engine.search(
        query=payload.query,
        threshold=payload.threshold,
        top_k=payload.top_k,
        enable_spellcheck=payload.enable_spellcheck,
        enable_abbreviations=payload.enable_abbreviations,
    )
    # Strip raw float embedding vector to keep response compact
    result.pop("query_embedding", None)
    return result


@router.get("/api/admin/playground/eval-cases")
def playground_list_eval_cases(_admin: dict = Depends(require_admin)):
    rt = get_runtime()
    return {"cases": rt.db.list_eval_cases()}


@router.post("/api/admin/playground/eval-cases")
def playground_add_eval_case(payload: EvalCaseCreate, _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    case = rt.db.create_eval_case(
        query=payload.query,
        expected_faq_id=payload.expected_faq_id,
        should_match=payload.should_match,
        language=payload.language,
        tag=payload.tag,
    )
    return {"case": case}


@router.delete("/api/admin/playground/eval-cases/{case_id}")
def playground_delete_eval_case(case_id: str, _admin: dict = Depends(require_admin)):
    rt = get_runtime()
    if not rt.db.delete_eval_case(case_id):
        raise HTTPException(status_code=404, detail="Evaluation test case not found.")
    return {"deleted": True, "id": case_id}


@router.post("/api/admin/playground/evaluate")
def playground_run_evaluation(payload: EvalRunRequest, _admin: dict = Depends(require_admin)):
    """Evaluate all predefined benchmark cases against expected FAQs and measure real accuracy & latency."""
    rt = get_runtime()
    settings = rt.db.get_settings()
    threshold = payload.threshold if payload.threshold is not None else float(settings["similarity_threshold"])
    enable_spellcheck = bool(settings["enable_spellcheck"])
    enable_abbreviations = bool(settings["enable_abbreviations"])

    cases = rt.db.list_eval_cases()
    results = []
    passed = 0
    latencies: list[float] = []
    t_batch0 = time.perf_counter()

    for c in cases:
        sr = rt.engine.search(
            query=c["query"],
            threshold=threshold,
            top_k=3,
            enable_spellcheck=enable_spellcheck,
            enable_abbreviations=enable_abbreviations,
        )
        best = sr["best_match"]
        actual_matched = bool(sr["matched"])
        actual_faq_id = best["faq_id"] if (actual_matched and best) else None

        if c["should_match"]:
            is_pass = actual_matched and (actual_faq_id == c["expected_faq_id"])
        else:
            is_pass = not actual_matched

        if is_pass:
            passed += 1
        latencies.append(sr["latency_ms"])

        results.append(
            {
                "id": c["id"],
                "query": c["query"],
                "tag": c["tag"],
                "language": c["language"],
                "should_match": c["should_match"],
                "expected_faq_id": c["expected_faq_id"],
                "actual_matched": actual_matched,
                "actual_faq_id": actual_faq_id,
                "actual_question": best["question"] if best else None,
                "semantic_score": best["semantic_score"] if best else 0.0,
                "keyword_score": best["keyword_score"] if best else 0.0,
                "hybrid_score": best["hybrid_score"] if best else 0.0,
                "threshold_applied": sr["threshold_applied"],
                "latency_ms": sr["latency_ms"],
                "passed": is_pass,
            }
        )

    total = len(cases)
    total_ms = round((time.perf_counter() - t_batch0) * 1000.0, 2)
    return {
        "threshold_used": threshold,
        "total_cases": total,
        "passed_cases": passed,
        "failed_cases": total - passed,
        "accuracy": round((passed / total) * 100.0, 2) if total > 0 else 0.0,
        "avg_latency_ms": round(sum(latencies) / len(latencies), 2) if latencies else 0.0,
        "total_batch_ms": total_ms,
        "results": results,
    }
