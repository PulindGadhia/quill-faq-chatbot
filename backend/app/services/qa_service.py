"""Shared Question-Answering pipeline orchestrator for Chat, Regenerate, and Landing Demo."""

from __future__ import annotations

import time
from typing import Any, Optional

from app.data import localized
from app.services import context
from app.services.runtime import AskoraRuntime


def format_assistant_answer(result: dict[str, Any], multilingual_enabled: bool = True) -> tuple[str, dict[str, Any]]:
    """Build clean Markdown answer and structured Answer Intelligence payload from engine search result."""
    trace = result["nlp_trace"]
    lang = trace.get("detected_language", "en")
    best = result["best_match"]
    matched = bool(result["matched"])
    related = result.get("related_questions", [])

    if matched and best is not None:
        answer_body = best["answer"]
        ambiguous = bool(result.get("ambiguous"))
        disambig = result.get("disambiguation_options", [])

        if lang == "hi" and multilingual_enabled:
            prefix = (
                "> *हिंदी प्रश्न पहचाना गया — यह उत्तर ज्ञान-आधार (Knowledge Base) से प्राप्त किया गया है:*\n\n"
            )
            content = prefix + answer_body
        elif lang == "gu" and multilingual_enabled:
            prefix = (
                "> *ગુજરાતી પ્રશ્ન ઓળખાયો — આ જવાબ જ્ઞાન-આધાર (Knowledge Base) માંથી મળ્યો છે:*\n\n"
            )
            content = prefix + answer_body
        elif ambiguous and len(disambig) > 1:
            content = "> Several FAQs fit your question. Here’s the closest one.\n\n" + answer_body
        else:
            content = answer_body

        intelligence = {
            "matched": True,
            "ambiguous": ambiguous,
            "disambiguation_options": disambig,
            "cross_encoder_score": result.get("cross_encoder_score"),
            "matched_faq": {
                "id": best["faq_id"],
                "question": best["question"],
                "category": best["category"],
                "source": best["source"],
                "is_demo": best["is_demo"],
                "is_verified": best["is_verified"],
            },
            "semantic_score": best["semantic_score"],
            "keyword_score": best["keyword_score"],
            "hybrid_score": best["hybrid_score"],
            "threshold_applied": result["threshold_applied"],
            "scoring_mode": result["scoring_mode"],
            "matching_keywords": best["matching_keywords"],
            "matched_variation": best["matched_variation"],
            "related_questions": related,
            "follow_up_suggestions": result.get("follow_up_suggestions", []),
            "latency_ms": result["latency_ms"],
            "knowledge_source": best["source"],
            "nlp_trace": trace,
        }
        return content, intelligence

    # Shared by chat, non-persistent demos and previews, including empty indexes.
    messages = {
        "en": "I couldn’t find a reliable answer in the FAQs. Try adding the topic or a few more details.",
        "hi": "मुझे इस सवाल का भरोसेमंद जवाब नहीं मिला। कृपया विषय या कुछ और जानकारी जोड़ें।",
        "gu": "મને આ પ્રશ્નનો વિશ્વસનીય જવાબ મળ્યો નથી. કૃપા કરીને વિષય અથવા થોડી વધુ વિગતો ઉમેરો.",
    }
    content = messages.get(lang, messages["en"]) if multilingual_enabled else messages["en"]
    if not multilingual_enabled and lang in {"hi", "gu"}:
        content = "Multilingual search is off. Please ask your question in English."
        related = []
    intelligence = {
        "matched": False,
        "ambiguous": False,
        "disambiguation_options": [],
        "cross_encoder_score": result.get("cross_encoder_score"),
        "matched_faq": None,
        "semantic_score": best["semantic_score"] if best else 0.0,
        "keyword_score": best["keyword_score"] if best else 0.0,
        "hybrid_score": best["hybrid_score"] if best else 0.0,
        "threshold_applied": result["threshold_applied"],
        "scoring_mode": result["scoring_mode"],
        "matching_keywords": best["matching_keywords"] if best else [],
        "matched_variation": best["matched_variation"] if best else None,
        "related_questions": related,
        "follow_up_suggestions": [
            {"faq_id": r["faq_id"], "question": r["question"], "category": r["category"]}
            for r in related[:3]
        ],
        "latency_ms": result["latency_ms"],
        "knowledge_source": "No FAQ matched",
        "nlp_trace": trace,
    }
    return content, intelligence


def execute_qa(
    runtime: AskoraRuntime,
    question: str,
    threshold_override: Optional[float] = None,
    conversation_id: Optional[str] = None,
    persist_telemetry: bool = True,
    previous_faq_id: str | None = None,
    previous_questions: list[str] | None = None,
) -> dict[str, Any]:
    """Execute NLP retrieval and optionally record telemetry / gaps / match counts."""
    settings = runtime.db.get_settings()
    threshold = threshold_override if threshold_override is not None else float(settings["similarity_threshold"])
    top_k = int(settings["top_k_results"])
    enable_spellcheck = bool(settings["enable_spellcheck"])
    enable_abbreviations = bool(settings["enable_abbreviations"])
    enable_multilingual = bool(settings["enable_multilingual"])

    started = time.perf_counter()
    engine = runtime.engine

    def search(text: str) -> dict:
        return engine.search(query=text, threshold=threshold, top_k=top_k,
                             enable_spellcheck=enable_spellcheck, enable_abbreviations=enable_abbreviations)

    result = search(question)
    trace = result["nlp_trace"]
    disabled_language = not enable_multilingual and trace["detected_language"] in {"hi", "gu"}
    previous = engine.faq_by_id.get(previous_faq_id) if previous_faq_id else None
    resolved = question
    text = localized.normalize(question)
    if not disabled_language:
        anchor, _ = context.route(text, previous, result, engine)
        if anchor and (previous_questions or anchor is not previous):
            resolved = anchor.question
    if resolved != question:
        candidate = search(resolved)
        if candidate["matched"]:
            result = candidate
            result["query"] = question
            result["nlp_trace"] = trace
            result["scoring_mode"] = "contextual_search"
        else:
            resolved = question

    if disabled_language:
        result["matched"] = False
    best = result["best_match"]
    curated = None
    if not disabled_language and result["matched"] and best and result["scoring_mode"] != "exact_question":
        history = previous_questions if best["faq_id"] == previous_faq_id else None
        curated = localized.passage(best, text, trace["detected_language"], history or [])

    result["latency_ms"] = round((time.perf_counter() - started) * 1000, 2)
    content, intelligence = format_assistant_answer(result, multilingual_enabled=enable_multilingual)
    matched = bool(result["matched"]) and bool(best)
    if curated and matched:
        content = curated
        intelligence["localized_passage"] = True
        intelligence["ambiguous"] = False
        intelligence["disambiguation_options"] = []
        intelligence["source_answer"] = best["answer"]
    if resolved != question:
        intelligence["resolved_question"] = resolved

    gap_record = None
    if persist_telemetry:
        if matched and best:
            runtime.db.increment_faq_match(best["faq_id"])
        else:
            gap_record = runtime.db.record_unanswered_question(
                question=question,
                normalized_question=trace.get("corrected_query") or trace.get("normalized_query") or question,
                detected_language=trace.get("detected_language", "en"),
                best_candidate_faq_id=best["faq_id"] if best else None,
                best_candidate_question=best["question"] if best else None,
                best_score=best["hybrid_score"] if best else 0.0,
                threshold_applied=result["threshold_applied"],
                embedding=result.get("query_embedding", []),
                conversation_id=conversation_id,
            )

    return {
        "search_result": result,
        "content": content,
        "intelligence": intelligence,
        "matched": matched,
        "gap_record": gap_record,
    }
