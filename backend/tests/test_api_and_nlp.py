"""End-to-end automated test suite for ASKORA AI NLP engine, API, auth, and analytics."""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import pytest
from fastapi.testclient import TestClient

from app.core.config import DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_USERNAME
from app.db import Database
from app.main import app
from app.nlp.engine import SemanticFAQEngine
from app.services.runtime import AskoraRuntime, set_runtime


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    tmp_dir = tmp_path_factory.mktemp("askora_test")
    db = Database(db_path=tmp_dir / "test.db")
    engine = SemanticFAQEngine()
    rt = AskoraRuntime(db=db, engine=engine)
    rt.sync_index(force_recompute=False)
    set_runtime(rt)

    with TestClient(app) as tc:
        yield tc


def _admin_headers(client: TestClient) -> dict[str, str]:
    res = client.post(
        "/api/auth/login",
        json={"username": DEFAULT_ADMIN_USERNAME, "password": DEFAULT_ADMIN_PASSWORD},
    )
    assert res.status_code == 200
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_seed_count_and_health(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["faq_count"] >= 100
    assert data["embedding_dim"] == 384


def test_admin_endpoints_require_auth(client: TestClient):
    assert client.get("/api/admin/faqs").status_code == 401
    assert client.get("/api/admin/analytics").status_code == 401
    assert client.get("/api/admin/gaps").status_code == 401
    assert client.put("/api/admin/settings", json={"similarity_threshold": 0.8}).status_code == 401
    assert client.post("/api/admin/playground/compare", json={"query": "test"}).status_code == 401


def test_analytics_starts_empty_without_fabricated_data(client: TestClient):
    headers = _admin_headers(client)
    res = client.get("/api/admin/analytics?days=30", headers=headers)
    assert res.status_code == 200
    a = res.json()["analytics"]
    assert a["total_questions"] == 0
    assert a["matched_questions"] == 0
    assert a["unanswered_questions"] == 0
    assert a["avg_semantic_score"] is None
    assert a["avg_latency_ms"] is None
    assert a["satisfaction_rate"] is None


def test_nlp_paraphrase_typos_abbreviations_and_multilingual(client: TestClient):
    # Paraphrase + conversational query
    r1 = client.post(
        "/api/chat/query",
        json={"question": "Hey Askora, I fell sick during exams and got hospitalized, what should I do?"},
    )
    assert r1.status_code == 200
    m1 = r1.json()["assistant_message"]
    assert m1["matched"] is True
    assert m1["matched_faq_id"] == "exm-05"
    assert m1["intelligence"]["latency_ms"] > 0
    assert 0.80 <= m1["semantic_score"] <= 1.0

    conv_id = r1.json()["conversation"]["id"]

    # Abbreviations + typos
    r2 = client.post(
        "/api/chat/query",
        json={"conversation_id": conv_id, "question": "scolarship renewl cgpa reqirement"},
    )
    assert r2.status_code == 200
    m2 = r2.json()["assistant_message"]
    assert m2["matched"] is True
    assert m2["matched_faq_id"] == "sch-02"
    assert len(m2["intelligence"]["nlp_trace"]["typo_corrections"]) >= 1

    # Hindi semantic matching
    r3 = client.post(
        "/api/chat/query",
        json={"conversation_id": conv_id, "question": "हॉस्टल में वाईफाई कैसे कनेक्ट करें?"},
    )
    assert r3.status_code == 200
    m3 = r3.json()["assistant_message"]
    assert m3["matched"] is True
    assert m3["matched_faq_id"] == "fac-02"
    assert m3["detected_language"] == "hi"

    # Gujarati semantic matching
    r4 = client.post(
        "/api/chat/query",
        json={"conversation_id": conv_id, "question": "સ્કોલરશિપ રિન્યૂ કરવા માટે કેટલો સીજીપીએ જરૂરી છે?"},
    )
    assert r4.status_code == 200
    m4 = r4.json()["assistant_message"]
    assert m4["matched"] is True
    assert m4["matched_faq_id"] == "sch-02"
    assert m4["detected_language"] == "gu"

    # Feedback & in-place regenerate (must NOT duplicate assistant bubbles)
    fb = client.post(f"/api/chat/messages/{m1['id']}/feedback", json={"feedback": "up", "note": "Clear policy"})
    assert fb.status_code == 200
    assert fb.json()["message"]["feedback"] == "up"

    msg_count_before = len(client.get(f"/api/conversations/{conv_id}").json()["conversation"]["messages"])
    regen = client.post(f"/api/chat/messages/{m1['id']}/regenerate")
    assert regen.status_code == 200
    assert regen.json()["assistant_message"]["id"] == m1["id"]
    assert regen.json()["assistant_message"]["matched_faq_id"] == "exm-05"
    assert regen.json()["assistant_message"]["feedback"] is None
    msg_count_after = len(client.get(f"/api/conversations/{conv_id}").json()["conversation"]["messages"])
    assert msg_count_after == msg_count_before

    # Rename, search, delete conversation
    ren = client.patch(f"/api/conversations/{conv_id}", json={"title": "Medical & Scholarship Inquiry"})
    assert ren.status_code == 200
    assert ren.json()["conversation"]["title"] == "Medical & Scholarship Inquiry"

    lst = client.get("/api/conversations?search=Scholarship")
    assert lst.status_code == 200
    assert any(c["id"] == conv_id for c in lst.json()["conversations"])


def test_ambiguous_queries_validation_and_adversarial_ood(client: TestClient):
    # Blank/whitespace query rejected with 422
    blank = client.post("/api/chat/query", json={"question": "   "})
    assert blank.status_code == 422

    # Broad / ambiguous query surfaces disambiguation options
    amb = client.post("/api/demo/query", json={"question": "certificate"})
    assert amb.status_code == 200
    amb_data = amb.json()
    assert amb_data["matched"] is True
    assert amb_data["intelligence"]["ambiguous"] is True
    assert len(amb_data["intelligence"]["disambiguation_options"]) >= 2

    # English, Hindi, and Gujarati adversarial OOD queries must be rejected
    for ood_q in [
        "How do I reset my Instagram password?",
        "What is the tuition fee for Harvard University?",
        "मुझे घर पर पिज़्ज़ा बनाने की रेसिपी बताओ",
        "આવતીકાલે અમદાવાદનું હવામાન કેવું રહેશે?",
    ]:
        res = client.post("/api/demo/query", json={"question": ood_q})
        assert res.status_code == 200
        assert res.json()["matched"] is False, f"Unexpected false positive for {ood_q}"


def test_knowledge_gap_detection_clustering_and_conversion(client: TestClient):
    headers = _admin_headers(client)

    # Ask two similar out-of-domain / missing campus policy questions
    g1 = client.post("/api/chat/query", json={"question": "Can students fly drones on campus for photography projects?"})
    g2 = client.post("/api/chat/query", json={"question": "What is the permission rule for flying camera drones on campus?"})
    assert g1.status_code == 200 and g1.json()["assistant_message"]["matched"] is False
    assert g1.json()["gap_logged"] is True
    assert g2.status_code == 200 and g2.json()["assistant_message"]["matched"] is False

    gaps_res = client.get("/api/admin/gaps?status=open&cluster_threshold=0.80", headers=headers)
    assert gaps_res.status_code == 200
    gaps_data = gaps_res.json()
    assert len(gaps_data["items"]) >= 2
    assert any(c["count"] >= 2 for c in gaps_data["clusters"])

    # Convert cluster into a verified FAQ
    drone_cluster = next(c for c in gaps_data["clusters"] if "drone" in c["representative_question"].lower())
    gap_ids = [item["id"] for item in drone_cluster["items"]]
    conv_res = client.post(
        "/api/admin/gaps/convert",
        headers=headers,
        json={
            "gap_ids": gap_ids,
            "category": "Campus Facilities",
            "question": "Are drones permitted on campus for academic or photography projects?",
            "answer": "Drone flights require prior written approval from Campus Security and the Innovation Center at least 48 hours in advance.",
            "keywords": ["drone", "uav", "photography", "campus security", "permission"],
            "variations": [],
            "source": "Campus Security Official Policy",
        },
    )
    assert conv_res.status_code == 200
    new_faq_id = conv_res.json()["faq"]["id"]

    # Immediately ask again — index was updated live so it must match now!
    follow = client.post("/api/chat/query", json={"question": "Do I need permission to fly a drone on campus?"})
    assert follow.status_code == 200
    assert follow.json()["assistant_message"]["matched"] is True
    assert follow.json()["assistant_message"]["matched_faq_id"] == new_faq_id


def test_playground_evaluation_benchmark(client: TestClient):
    headers = _admin_headers(client)
    res = client.post("/api/admin/playground/evaluate", headers=headers, json={"threshold": 0.80})
    assert res.status_code == 200
    ev = res.json()
    assert ev["total_cases"] == 24
    assert ev["accuracy"] == 100.0
    assert ev["avg_latency_ms"] > 0


def test_admin_crud_csv_import_and_real_analytics(client: TestClient):
    headers = _admin_headers(client)

    # Bulk CSV import
    csv_payload = (
        "category,question,answer,keywords,variations\n"
        "Student Services,How do I book a music practice room?,Book soundproof practice rooms via the Campus Life portal.,music|practice room|booking,Can students reserve music rooms?"
    )
    imp = client.post(
        "/api/admin/faqs/import/csv",
        headers=headers,
        data={"csv_text": csv_payload, "replace_existing": "false"},
    )
    assert imp.status_code == 200
    assert imp.json()["import_summary"]["inserted"] == 1

    # Export JSON
    exp = client.get("/api/admin/faqs/export?format=json", headers=headers)
    assert exp.status_code == 200
    assert len(exp.json()["faqs"]) >= 113

    # Real analytics populated from actual test queries above
    # (note: in-place regenerate clears prior feedback on that message so thumbs_up is 0 unless re-voted)
    ana = client.get("/api/admin/analytics?days=30", headers=headers)
    assert ana.status_code == 200
    stats = ana.json()["analytics"]
    assert stats["total_questions"] >= 7
    assert stats["matched_questions"] >= 5
    assert stats["unanswered_questions"] >= 2


def test_categories_settings_demo_and_pack_replaceability(client: TestClient):
    headers = _admin_headers(client)

    # Landing demo must NOT increment analytics query count
    before = client.get("/api/admin/analytics?days=30", headers=headers).json()["analytics"]["total_questions"]
    demo = client.post("/api/demo/query", json={"question": "What are the library timings?"})
    assert demo.status_code == 200
    assert demo.json()["matched"] is True
    after = client.get("/api/admin/analytics?days=30", headers=headers).json()["analytics"]["total_questions"]
    assert before == after

    # Category create & rename
    c_res = client.post(
        "/api/admin/categories",
        headers=headers,
        json={"name": "Research Grants", "description": "Fellowships", "color": "#0F766E"},
    )
    assert c_res.status_code == 200
    r_res = client.put(
        "/api/admin/categories/Research%20Grants",
        headers=headers,
        json={"new_name": "Research & Innovation"},
    )
    assert r_res.status_code == 200
    assert any(c["name"] == "Research & Innovation" for c in r_res.json()["categories"])

    # Playground side-by-side comparison
    pg = client.post(
        "/api/admin/playground/compare",
        headers=headers,
        json={
            "query": "hw much attn req for sem exams",
            "threshold": 0.81,
            "top_k": 5,
            "enable_spellcheck": True,
            "enable_abbreviations": True,
        },
    )
    assert pg.status_code == 200
    pg_data = pg.json()
    assert len(pg_data["candidates"]) == 5
    assert len(pg_data["semantic_top"]) == 5
    assert len(pg_data["keyword_top"]) == 5

    # Settings update
    upd = client.put(
        "/api/admin/settings",
        headers=headers,
        json={"similarity_threshold": 0.82, "enable_multilingual": True},
    )
    assert upd.status_code == 200
    assert upd.json()["settings"]["similarity_threshold"] == 0.82

    # Switch to SaaS pack and restore University Demo pack cleanly
    p1 = client.post("/api/admin/packs/load", headers=headers, json={"pack_id": "saas_support_demo"})
    assert p1.status_code == 200
    assert p1.json()["index_stats"]["total_faqs"] == 6
    p2 = client.post("/api/admin/packs/load", headers=headers, json={"pack_id": "university_demo"})
    assert p2.status_code == 200
    assert p2.json()["index_stats"]["total_faqs"] == 112



def test_all_saved_questions_return_their_own_answers(client):
    records = client.get("/api/explorer/overview").json()["faqs"]
    assert len(records) == 112
    for faq in records:
        res = client.post("/api/demo/query", json={
            "question": faq["question"].swapcase().rstrip("?") + " ?", "threshold": 0.98,
        })
        data = res.json()
        assert data["matched"], faq["id"]
        assert data["intelligence"]["matched_faq"]["id"] == faq["id"]
        assert data["answer"] == faq["answer"]
        assert data["intelligence"]["scoring_mode"] == "exact_question"


def test_demo_and_chat_distinguish_rejected_candidates(client):
    payload = {"question": "How do I reset my Instagram password?"}
    demo = client.post("/api/demo/query", json=payload).json()
    assert not demo["matched"]
    assert "logged" not in demo["answer"]
    assert demo["intelligence"]["matched_faq"] is None
    chat = client.post("/api/chat/query", json=payload).json()
    assert chat["gap_logged"]
    assert chat["assistant_message"]["matched_faq_id"] is None
    assert chat["assistant_message"]["matched_faq_question"] is None


def test_empty_index_and_restart(tmp_path):
    from app.services.qa_service import execute_qa
    path = tmp_path / "blank.db"
    db = Database(db_path=path)
    with db.connect() as connection:
        connection.execute("DELETE FROM faqs")
    runtime = AskoraRuntime(db=Database(db_path=path))
    assert not runtime.db.list_faqs()
    for question in ["Where is the library?", "शुल्क कितना है?", "ફી કેટલી છે?"]:
        result = execute_qa(runtime, question, persist_telemetry=False)
        assert not result["matched"]
        assert result["content"]
        assert result["intelligence"]["matched_faq"] is None


def test_regenerate_context_is_bounded():
    from app.routers.chat import conversation_context
    conversation = [{"id": "a", "role": "user", "content": "previous"},
                    {"id": "b", "role": "assistant", "matched": True, "matched_faq_id": "one"},
                    {"id": "c", "role": "user", "content": "current"},
                    {"id": "d", "role": "assistant", "matched": True, "matched_faq_id": "two"}]
    assert conversation_context(conversation, before="c") == {
        "previous_faq_id": "one", "previous_questions": ["previous"]}
    assert conversation_context(conversation, before="a") == {}


def test_homepage_followup_into_chat_and_regenerate(client, monkeypatch):
    payload = {"question": "અને ૨૫% વાળી માટે?", "previous_faq_id": "sch-02",
               "previous_question": "સ્કોલરશિપ રિન્યૂ કરવા માટે કેટલો સીજીપીએ જરૂરી છે?"}
    demo = client.post("/api/demo/query", json=payload).json()
    assert "7.50" in demo["answer"] and "બેકલોગ" in demo["answer"]
    msg = client.post("/api/chat/query", json=payload).json()["assistant_message"]
    assert msg["content"] == demo["answer"]
    fresh = client.post(f"/api/chat/messages/{msg['id']}/regenerate").json()["assistant_message"]
    assert fresh["content"] == msg["content"]


def test_custom_answer_never_uses_demo_translation():
    from app.data import localized
    updated = dict(localized.SEED["fac-01"], faq_id="fac-01", answer="Closed on Sundays.")
    assert localized.passage(updated, "रविवार को भी?", "hi", []) is None


@pytest.mark.parametrize("question,expected", [
    ("और समीक्षा किस सेमेस्टर के बाद होती है?", "स्प्रिंग"),
    ("અને સ્કોલરશિપની સમીક્ષા કયા સેમેસ્ટર પછી થાય છે?", "સ્પ્રિંગ"),
])
def test_localized_scholarship_review_followup(client, monkeypatch, question, expected):
    response = client.post("/api/demo/query", json={
        "question": question,
        "previous_faq_id": "sch-02",
        "previous_question": "What is the CGPA required to renew a scholarship each year?",
    }).json()
    assert response["intelligence"]["matched_faq"]["id"] == "sch-02"
    assert expected in response["answer"]
