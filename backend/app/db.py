"""SQLite persistence layer for Quill."""

from __future__ import annotations

import json
import re
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterator, Optional

import numpy as np

from app.core.config import DB_PATH, DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_USERNAME, EMBEDDING_MODEL_NAME
from app.core.security import hash_password
from app.data.seed_data import CATEGORIES_SEED, UNIVERSITY_FAQS
from app.data.templates import KNOWLEDGE_PACKS

DEFAULT_SETTINGS: dict[str, Any] = {
    "similarity_threshold": 0.80,
    "top_k_results": 5,
    "enable_spellcheck": True,
    "enable_abbreviations": True,
    "enable_multilingual": True,
    "organization_name": "Aurelia University (Demonstration KB)",
    "assistant_name": "Quill",
    "active_pack": "university_demo",
}

DEFAULT_EVAL_CASES: list[dict[str, Any]] = [
    {"id": "eval-01", "query": "What is the minimum attendance needed before final exams?", "expected_faq_id": "aca-01", "should_match": True, "language": "en", "tag": "paraphrase"},
    {"id": "eval-02", "query": "hw much attn req for sem exams", "expected_faq_id": "aca-01", "should_match": True, "language": "en", "tag": "abbreviation+typo"},
    {"id": "eval-03", "query": "scolarship renewl cgpa reqirement", "expected_faq_id": "sch-02", "should_match": True, "language": "en", "tag": "spelling_error"},
    {"id": "eval-04", "query": "how to get noc for summer intership", "expected_faq_id": "int-02", "should_match": True, "language": "en", "tag": "abbreviation+typo"},
    {"id": "eval-05", "query": "forgot erp passwrd how to login", "expected_faq_id": "stu-02", "should_match": True, "language": "en", "tag": "abbreviation+typo"},
    {"id": "eval-06", "query": "Hey Quill, I fell sick during exams and got hospitalized, what should I do?", "expected_faq_id": "exm-05", "should_match": True, "language": "en", "tag": "conversational"},
    {"id": "eval-07", "query": "If I cancel my admission 20 days before classes begin will I get a full refund?", "expected_faq_id": "adm-06", "should_match": True, "language": "en", "tag": "paraphrase"},
    {"id": "eval-08", "query": "How do I convert my CGPA into percentage?", "expected_faq_id": "aca-02", "should_match": True, "language": "en", "tag": "paraphrase"},
    {"id": "eval-09", "query": "Can I switch my engineering branch from ECE to CSE after 1st year?", "expected_faq_id": "aca-05", "should_match": True, "language": "en", "tag": "paraphrase"},
    {"id": "eval-10", "query": "How to apply for paper rechecking if marks look wrong?", "expected_faq_id": "exm-03", "should_match": True, "language": "en", "tag": "paraphrase"},
    {"id": "eval-11", "query": "Explain Dream and Super-Dream placement offer rules", "expected_faq_id": "plc-02", "should_match": True, "language": "en", "tag": "paraphrase"},
    {"id": "eval-12", "query": "What time does the central library close and is it open 24/7 during exams?", "expected_faq_id": "fac-01", "should_match": True, "language": "en", "tag": "paraphrase"},
    {"id": "eval-13", "query": "Is there confidential mental health counseling on campus?", "expected_faq_id": "stu-04", "should_match": True, "language": "en", "tag": "paraphrase"},
    {"id": "eval-14", "query": "छात्रवृत्ति जारी रखने के लिए कितना सीजीपीए चाहिए?", "expected_faq_id": "sch-02", "should_match": True, "language": "hi", "tag": "multilingual_hi"},
    {"id": "eval-15", "query": "हॉस्टल में वाईफाई कैसे कनेक्ट करें?", "expected_faq_id": "fac-02", "should_match": True, "language": "hi", "tag": "multilingual_hi"},
    {"id": "eval-16", "query": "સ્કોલરશિપ રિન્યૂ કરવા માટે કેટલો સીજીપીએ જરૂરી છે?", "expected_faq_id": "sch-02", "should_match": True, "language": "gu", "tag": "multilingual_gu"},
    {"id": "eval-17", "query": "પરીક્ષાનું હોલ ટિકિટ કે એડમિટ કાર્ડ કેવી રીતે ડાઉનલોડ કરવું?", "expected_faq_id": "exm-01", "should_match": True, "language": "gu", "tag": "multilingual_gu"},
    {"id": "eval-18", "query": "What is the best recipe for chocolate chip cookies?", "expected_faq_id": None, "should_match": False, "language": "en", "tag": "out_of_domain"},
    {"id": "eval-19", "query": "How do I renew my driver license in California?", "expected_faq_id": None, "should_match": False, "language": "en", "tag": "out_of_domain"},
    {"id": "eval-20", "query": "How do I reset my Netflix account password?", "expected_faq_id": None, "should_match": False, "language": "en", "tag": "adversarial_ood"},
    {"id": "eval-21", "query": "If my father loses his job suddenly can the college give emergency money help?", "expected_faq_id": "sch-10", "should_match": True, "language": "en", "tag": "hard_paraphrase"},
    {"id": "eval-22", "query": "How do I reset my Instagram password?", "expected_faq_id": None, "should_match": False, "language": "en", "tag": "adversarial_ood"},
    {"id": "eval-23", "query": "मुझे घर पर पिज़्ज़ा बनाने की रेसिपी बताओ", "expected_faq_id": None, "should_match": False, "language": "hi", "tag": "multilingual_ood_hi"},
    {"id": "eval-24", "query": "આવતીકાલે અમદાવાદનું હવામાન કેવું રહેશે?", "expected_faq_id": None, "should_match": False, "language": "gu", "tag": "multilingual_ood_gu"},
]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Database:
    """Thread-safe SQLite manager for Quill."""

    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()
        self._seed_defaults()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA journal_mode = WAL;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS categories (
                    name TEXT PRIMARY KEY,
                    description TEXT NOT NULL DEFAULT '',
                    color TEXT NOT NULL DEFAULT '#0F766E',
                    icon TEXT NOT NULL DEFAULT 'Folder',
                    display_order INTEGER NOT NULL DEFAULT 100,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS faqs (
                    id TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    keywords_json TEXT NOT NULL DEFAULT '[]',
                    variations_json TEXT NOT NULL DEFAULT '[]',
                    source TEXT NOT NULL DEFAULT '',
                    is_demo INTEGER NOT NULL DEFAULT 1,
                    is_verified INTEGER NOT NULL DEFAULT 0,
                    language TEXT NOT NULL DEFAULT 'en',
                    view_count INTEGER NOT NULL DEFAULT 0,
                    match_count INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS faq_embeddings (
                    faq_id TEXT PRIMARY KEY,
                    model_name TEXT NOT NULL,
                    content_hash TEXT NOT NULL,
                    num_vectors INTEGER NOT NULL,
                    embedding_dim INTEGER NOT NULL,
                    vector_blob BLOB NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (faq_id) REFERENCES faqs(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id TEXT PRIMARY KEY,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    matched INTEGER,
                    matched_faq_id TEXT,
                    matched_faq_question TEXT,
                    matched_category TEXT,
                    knowledge_source TEXT,
                    semantic_score REAL,
                    keyword_score REAL,
                    hybrid_score REAL,
                    threshold_applied REAL,
                    latency_ms REAL,
                    detected_language TEXT,
                    intelligence_json TEXT,
                    feedback TEXT,
                    feedback_note TEXT,
                    feedback_at TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS query_logs (
                    id TEXT PRIMARY KEY,
                    question TEXT NOT NULL,
                    matched INTEGER NOT NULL,
                    faq_id TEXT,
                    faq_question TEXT,
                    category TEXT,
                    semantic_score REAL NOT NULL,
                    keyword_score REAL NOT NULL,
                    hybrid_score REAL NOT NULL,
                    latency_ms REAL NOT NULL,
                    detected_language TEXT NOT NULL,
                    feedback TEXT,
                    message_id TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS unanswered_questions (
                    id TEXT PRIMARY KEY,
                    question TEXT NOT NULL,
                    normalized_question TEXT NOT NULL,
                    detected_language TEXT NOT NULL DEFAULT 'en',
                    best_candidate_faq_id TEXT,
                    best_candidate_question TEXT,
                    best_score REAL NOT NULL DEFAULT 0.0,
                    threshold_applied REAL NOT NULL DEFAULT 0.81,
                    embedding_blob BLOB,
                    status TEXT NOT NULL DEFAULT 'open',
                    resolved_faq_id TEXT,
                    conversation_id TEXT,
                    created_at TEXT NOT NULL,
                    resolved_at TEXT
                );

                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS admin_users (
                    username TEXT PRIMARY KEY,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'admin',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS evaluation_cases (
                    id TEXT PRIMARY KEY,
                    query TEXT NOT NULL,
                    expected_faq_id TEXT,
                    should_match INTEGER NOT NULL DEFAULT 1,
                    language TEXT NOT NULL DEFAULT 'en',
                    tag TEXT NOT NULL DEFAULT 'paraphrase',
                    created_at TEXT NOT NULL
                );
                """
            )

    def _seed_defaults(self) -> None:
        now = utc_now_iso()
        with self.connect() as conn:
            fresh_install = conn.execute("SELECT 1 FROM settings LIMIT 1").fetchone() is None
            # Seed settings if empty
            for key, val in DEFAULT_SETTINGS.items():
                conn.execute(
                    "INSERT OR IGNORE INTO settings(key, value_json, updated_at) VALUES (?, ?, ?)",
                    (key, json.dumps(val), now),
                )

            # Seed default admin user if no admin exists
            admin_count = conn.execute("SELECT COUNT(*) FROM admin_users").fetchone()[0]
            if admin_count == 0:
                conn.execute(
                    "INSERT INTO admin_users(username, password_hash, role, created_at, updated_at) VALUES (?, ?, 'admin', ?, ?)",
                    (DEFAULT_ADMIN_USERNAME, hash_password(DEFAULT_ADMIN_PASSWORD), now, now),
                )

            # Never restore deleted sample data on restart.
            if not fresh_install:
                return
            cat_count = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
            if cat_count == 0:
                for cat in CATEGORIES_SEED:
                    conn.execute(
                        "INSERT INTO categories(name, description, color, icon, display_order, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                        (cat["name"], cat["description"], cat["color"], cat["icon"], cat["display_order"], now),
                    )

            faq_count = conn.execute("SELECT COUNT(*) FROM faqs").fetchone()[0]
            if faq_count == 0:
                for f in UNIVERSITY_FAQS:
                    conn.execute(
                        """
                        INSERT INTO faqs(
                            id, category, question, answer, keywords_json, variations_json,
                            source, is_demo, is_verified, language, view_count, match_count,
                            created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?, ?)
                        """,
                        (
                            f["id"],
                            f["category"],
                            f["question"],
                            f["answer"],
                            json.dumps(f.get("keywords", [])),
                            json.dumps(f.get("variations", [])),
                            f.get("source", ""),
                            1 if f.get("is_demo", True) else 0,
                            1 if f.get("is_verified", False) else 0,
                            f.get("language", "en"),
                            now,
                            now,
                        ),
                    )

            eval_count = conn.execute("SELECT COUNT(*) FROM evaluation_cases").fetchone()[0]
            if eval_count == 0:
                for ec in DEFAULT_EVAL_CASES:
                    conn.execute(
                        """
                        INSERT INTO evaluation_cases(id, query, expected_faq_id, should_match, language, tag, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            ec["id"],
                            ec["query"],
                            ec["expected_faq_id"],
                            1 if ec["should_match"] else 0,
                            ec["language"],
                            ec["tag"],
                            now,
                        ),
                    )

    # ------------------------------------------------------------------
    # Settings & Admin Users
    # ------------------------------------------------------------------
    def get_settings(self) -> dict[str, Any]:
        with self.connect() as conn:
            rows = conn.execute("SELECT key, value_json FROM settings").fetchall()
        data = dict(DEFAULT_SETTINGS)
        for row in rows:
            data[row["key"]] = json.loads(row["value_json"])
        # Keep existing installations and custom names intact.
        if data["assistant_name"] == "ASKORA AI":
            data["assistant_name"] = DEFAULT_SETTINGS["assistant_name"]
        return data

    def update_settings(self, updates: dict[str, Any]) -> dict[str, Any]:
        now = utc_now_iso()
        with self.connect() as conn:
            for key, val in updates.items():
                if key in DEFAULT_SETTINGS:
                    conn.execute(
                        """
                        INSERT INTO settings(key, value_json, updated_at) VALUES (?, ?, ?)
                        ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json, updated_at = excluded.updated_at
                        """,
                        (key, json.dumps(val), now),
                    )
        return self.get_settings()

    def get_admin_user(self, username: str) -> Optional[dict[str, Any]]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM admin_users WHERE username = ?", (username,)).fetchone()
        return dict(row) if row else None

    def update_admin_password(self, username: str, new_password: str) -> None:
        now = utc_now_iso()
        with self.connect() as conn:
            conn.execute(
                "UPDATE admin_users SET password_hash = ?, updated_at = ? WHERE username = ?",
                (hash_password(new_password), now, username),
            )

    # ------------------------------------------------------------------
    # Categories
    # ------------------------------------------------------------------
    def list_categories(self) -> list[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT c.*, COUNT(f.id) AS faq_count
                FROM categories c
                LEFT JOIN faqs f ON f.category = c.name
                GROUP BY c.name
                ORDER BY c.display_order ASC, c.name ASC
                """
            ).fetchall()
        return [dict(r) for r in rows]

    def upsert_category(
        self,
        name: str,
        description: str = "",
        color: str = "#0F766E",
        icon: str = "Folder",
        display_order: int = 50,
    ) -> dict[str, Any]:
        now = utc_now_iso()
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO categories(name, description, color, icon, display_order, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    description = excluded.description,
                    color = excluded.color,
                    icon = excluded.icon,
                    display_order = excluded.display_order
                """,
                (name.strip(), description, color, icon, display_order, now),
            )
            row = conn.execute(
                """
                SELECT c.*, COUNT(f.id) AS faq_count
                FROM categories c
                LEFT JOIN faqs f ON f.category = c.name
                WHERE c.name = ?
                GROUP BY c.name
                """,
                (name.strip(),),
            ).fetchone()
        return dict(row)

    def rename_category(self, old_name: str, new_name: str, description: Optional[str] = None, color: Optional[str] = None) -> bool:
        with self.connect() as conn:
            existing = conn.execute("SELECT * FROM categories WHERE name = ?", (old_name,)).fetchone()
            if not existing:
                return False
            desc = description if description is not None else existing["description"]
            col = color if color is not None else existing["color"]
            if old_name != new_name:
                conn.execute(
                    "INSERT OR IGNORE INTO categories(name, description, color, icon, display_order, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (new_name, desc, col, existing["icon"], existing["display_order"], existing["created_at"]),
                )
                conn.execute("UPDATE faqs SET category = ? WHERE category = ?", (new_name, old_name))
                conn.execute("DELETE FROM categories WHERE name = ?", (old_name,))
            else:
                conn.execute("UPDATE categories SET description = ?, color = ? WHERE name = ?", (desc, col, old_name))
        return True

    def delete_category(self, name: str, fallback_category: Optional[str] = None) -> bool:
        with self.connect() as conn:
            existing = conn.execute("SELECT name FROM categories WHERE name = ?", (name,)).fetchone()
            if not existing:
                return False
            if fallback_category and fallback_category != name:
                conn.execute("UPDATE faqs SET category = ? WHERE category = ?", (fallback_category, name))
            else:
                conn.execute("DELETE FROM faqs WHERE category = ?", (name,))
            conn.execute("DELETE FROM categories WHERE name = ?", (name,))
        return True

    # ------------------------------------------------------------------
    # FAQs & Embedding Cache
    # ------------------------------------------------------------------
    @staticmethod
    def _row_to_faq(row: sqlite3.Row) -> dict[str, Any]:
        d = dict(row)
        d["keywords"] = json.loads(d.pop("keywords_json", "[]"))
        d["variations"] = json.loads(d.pop("variations_json", "[]"))
        d["is_demo"] = bool(d.get("is_demo", 1))
        d["is_verified"] = bool(d.get("is_verified", 0))
        return d

    def list_faqs(self, category: Optional[str] = None, search: Optional[str] = None) -> list[dict[str, Any]]:
        query = "SELECT * FROM faqs WHERE 1=1"
        params: list[Any] = []
        if category and category.lower() != "all":
            query += " AND LOWER(category) = LOWER(?)"
            params.append(category.strip())
        if search and search.strip():
            escaped = search.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            like = f"%{escaped}%"
            query += (
                " AND (question LIKE ? ESCAPE '\\' OR answer LIKE ? ESCAPE '\\' "
                "OR keywords_json LIKE ? ESCAPE '\\' OR variations_json LIKE ? ESCAPE '\\' "
                "OR category LIKE ? ESCAPE '\\')"
            )
            params.extend([like, like, like, like, like])
        query += " ORDER BY category ASC, id ASC"
        with self.connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._row_to_faq(r) for r in rows]

    def get_faq(self, faq_id: str) -> Optional[dict[str, Any]]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM faqs WHERE id = ?", (faq_id,)).fetchone()
        return self._row_to_faq(row) if row else None

    def create_faq(self, payload: dict[str, Any]) -> dict[str, Any]:
        now = utc_now_iso()
        raw_id = (payload.get("id") or "").strip()
        sanitized = re.sub(r"[^a-zA-Z0-9_-]+", "-", raw_id).strip("-") if raw_id else ""
        faq_id = sanitized or f"faq-{uuid.uuid4().hex[:8]}"
        cat = payload["category"].strip()
        with self.connect() as conn:
            # Ensure category exists
            conn.execute(
                "INSERT OR IGNORE INTO categories(name, description, color, icon, display_order, created_at) VALUES (?, '', '#0F766E', 'Folder', 90, ?)",
                (cat, now),
            )
            conn.execute(
                """
                INSERT INTO faqs(
                    id, category, question, answer, keywords_json, variations_json,
                    source, is_demo, is_verified, language, view_count, match_count,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?, ?)
                """,
                (
                    faq_id,
                    cat,
                    payload["question"].strip(),
                    payload["answer"].strip(),
                    json.dumps([k.strip() for k in payload.get("keywords", []) if k.strip()]),
                    json.dumps([v.strip() for v in payload.get("variations", []) if v.strip()]),
                    (payload.get("source") or "Administrator Verified Knowledge Base").strip(),
                    1 if payload.get("is_demo", False) else 0,
                    1 if payload.get("is_verified", True) else 0,
                    payload.get("language", "en"),
                    now,
                    now,
                ),
            )
        return self.get_faq(faq_id)  # type: ignore[return-value]

    def update_faq(self, faq_id: str, updates: dict[str, Any]) -> Optional[dict[str, Any]]:
        existing = self.get_faq(faq_id)
        if not existing:
            return None
        now = utc_now_iso()
        cat = updates.get("category", existing["category"]).strip()
        with self.connect() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO categories(name, description, color, icon, display_order, created_at) VALUES (?, '', '#0F766E', 'Folder', 90, ?)",
                (cat, now),
            )
            conn.execute(
                """
                UPDATE faqs SET
                    category = ?,
                    question = ?,
                    answer = ?,
                    keywords_json = ?,
                    variations_json = ?,
                    source = ?,
                    is_demo = ?,
                    is_verified = ?,
                    language = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    cat,
                    updates.get("question", existing["question"]).strip(),
                    updates.get("answer", existing["answer"]).strip(),
                    json.dumps([k.strip() for k in updates.get("keywords", existing["keywords"]) if k.strip()]),
                    json.dumps([v.strip() for v in updates.get("variations", existing["variations"]) if v.strip()]),
                    updates.get("source", existing["source"]).strip(),
                    1 if updates.get("is_demo", existing["is_demo"]) else 0,
                    1 if updates.get("is_verified", existing["is_verified"]) else 0,
                    updates.get("language", existing["language"]),
                    now,
                    faq_id,
                ),
            )
        return self.get_faq(faq_id)

    def delete_faq(self, faq_id: str) -> bool:
        with self.connect() as conn:
            cur = conn.execute("DELETE FROM faqs WHERE id = ?", (faq_id,))
        return cur.rowcount > 0

    def increment_faq_view(self, faq_id: str) -> None:
        with self.connect() as conn:
            conn.execute("UPDATE faqs SET view_count = view_count + 1 WHERE id = ?", (faq_id,))

    def increment_faq_match(self, faq_id: str) -> None:
        with self.connect() as conn:
            conn.execute("UPDATE faqs SET match_count = match_count + 1 WHERE id = ?", (faq_id,))

    def bulk_upsert_faqs(self, records: list[dict[str, Any]], replace_existing: bool = False) -> dict[str, int]:
        now = utc_now_iso()
        inserted = 0
        updated = 0
        with self.connect() as conn:
            if replace_existing:
                conn.execute("DELETE FROM faq_embeddings")
                conn.execute("DELETE FROM faqs")
                conn.execute("DELETE FROM categories")

            for rec in records:
                cat = (rec.get("category") or "General").strip()
                conn.execute(
                    "INSERT OR IGNORE INTO categories(name, description, color, icon, display_order, created_at) VALUES (?, '', '#0F766E', 'Folder', 90, ?)",
                    (cat, now),
                )
                faq_id = (rec.get("id") or "").strip() or f"faq-{uuid.uuid4().hex[:8]}"
                exists = conn.execute("SELECT id FROM faqs WHERE id = ?", (faq_id,)).fetchone()
                kw_json = json.dumps([str(k).strip() for k in rec.get("keywords", []) if str(k).strip()])
                var_json = json.dumps([str(v).strip() for v in rec.get("variations", []) if str(v).strip()])
                src = (rec.get("source") or "Imported Knowledge Base").strip()
                is_demo = 1 if rec.get("is_demo", False) else 0
                is_verified = 1 if rec.get("is_verified", True) else 0
                lang = rec.get("language", "en")

                if exists:
                    conn.execute(
                        """
                        UPDATE faqs SET category=?, question=?, answer=?, keywords_json=?, variations_json=?,
                            source=?, is_demo=?, is_verified=?, language=?, updated_at=?
                        WHERE id=?
                        """,
                        (cat, rec["question"].strip(), rec["answer"].strip(), kw_json, var_json, src, is_demo, is_verified, lang, now, faq_id),
                    )
                    updated += 1
                else:
                    conn.execute(
                        """
                        INSERT INTO faqs(
                            id, category, question, answer, keywords_json, variations_json,
                            source, is_demo, is_verified, language, view_count, match_count,
                            created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?, ?)
                        """,
                        (faq_id, cat, rec["question"].strip(), rec["answer"].strip(), kw_json, var_json, src, is_demo, is_verified, lang, now, now),
                    )
                    inserted += 1
        return {"inserted": inserted, "updated": updated}

    def load_pack(self, pack_id: str) -> dict[str, Any]:
        if pack_id not in KNOWLEDGE_PACKS:
            raise ValueError(f"Unknown knowledge pack '{pack_id}'")
        pack = KNOWLEDGE_PACKS[pack_id]
        now = utc_now_iso()
        with self.connect() as conn:
            conn.execute("DELETE FROM faq_embeddings")
            conn.execute("DELETE FROM faqs")
            conn.execute("DELETE FROM categories")
            for cat in pack["categories"]:
                conn.execute(
                    "INSERT INTO categories(name, description, color, icon, display_order, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (cat["name"], cat["description"], cat["color"], cat["icon"], cat["display_order"], now),
                )
        res = self.bulk_upsert_faqs(pack["faqs"], replace_existing=False)
        self.update_settings({"active_pack": pack_id, "organization_name": pack["name"]})
        return {"pack": pack_id, **res}

    def get_cached_embedding(self, faq_id: str, content_hash: str) -> Optional[np.ndarray]:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT model_name, content_hash, num_vectors, embedding_dim, vector_blob FROM faq_embeddings WHERE faq_id = ?",
                (faq_id,),
            ).fetchone()
        if not row:
            return None
        if row["model_name"] != EMBEDDING_MODEL_NAME or row["content_hash"] != content_hash:
            return None
        arr = np.frombuffer(row["vector_blob"], dtype=np.float32)
        expected = int(row["num_vectors"]) * int(row["embedding_dim"])
        if arr.size != expected:
            return None
        return arr.reshape((int(row["num_vectors"]), int(row["embedding_dim"]))).copy()

    def save_cached_embedding(self, faq_id: str, content_hash: str, vectors: np.ndarray) -> None:
        now = utc_now_iso()
        arr = np.asarray(vectors, dtype=np.float32)
        num_vectors, embedding_dim = arr.shape
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO faq_embeddings(faq_id, model_name, content_hash, num_vectors, embedding_dim, vector_blob, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(faq_id) DO UPDATE SET
                    model_name = excluded.model_name,
                    content_hash = excluded.content_hash,
                    num_vectors = excluded.num_vectors,
                    embedding_dim = excluded.embedding_dim,
                    vector_blob = excluded.vector_blob,
                    updated_at = excluded.updated_at
                """,
                (faq_id, EMBEDDING_MODEL_NAME, content_hash, num_vectors, embedding_dim, arr.tobytes(), now),
            )

    def clear_embedding_cache(self) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM faq_embeddings")

    # ------------------------------------------------------------------
    # Conversations & Messages
    # ------------------------------------------------------------------
    def list_conversations(self, search: Optional[str] = None) -> list[dict[str, Any]]:
        with self.connect() as conn:
            if search and search.strip():
                escaped = search.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
                like = f"%{escaped}%"
                rows = conn.execute(
                    """
                    SELECT DISTINCT c.*,
                        (SELECT COUNT(*) FROM messages m WHERE m.conversation_id = c.id) AS message_count,
                        (SELECT m2.content FROM messages m2 WHERE m2.conversation_id = c.id ORDER BY m2.created_at DESC LIMIT 1) AS last_message
                    FROM conversations c
                    LEFT JOIN messages m ON m.conversation_id = c.id
                    WHERE c.title LIKE ? ESCAPE '\\' OR m.content LIKE ? ESCAPE '\\'
                    ORDER BY c.updated_at DESC
                    """,
                    (like, like),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT c.*,
                        (SELECT COUNT(*) FROM messages m WHERE m.conversation_id = c.id) AS message_count,
                        (SELECT m2.content FROM messages m2 WHERE m2.conversation_id = c.id ORDER BY m2.created_at DESC LIMIT 1) AS last_message
                    FROM conversations c
                    ORDER BY c.updated_at DESC
                    """
                ).fetchall()
        return [dict(r) for r in rows]

    def create_conversation(self, title: str = "New Conversation") -> dict[str, Any]:
        now = utc_now_iso()
        conv_id = f"conv-{uuid.uuid4().hex[:12]}"
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO conversations(id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (conv_id, title.strip() or "New Conversation", now, now),
            )
            row = conn.execute("SELECT * FROM conversations WHERE id = ?", (conv_id,)).fetchone()
        res = dict(row)
        res["message_count"] = 0
        res["last_message"] = None
        return res

    def get_conversation(self, conv_id: str) -> Optional[dict[str, Any]]:
        with self.connect() as conn:
            conv = conn.execute("SELECT * FROM conversations WHERE id = ?", (conv_id,)).fetchone()
            if not conv:
                return None
            msgs = conn.execute(
                "SELECT * FROM messages WHERE conversation_id = ? ORDER BY created_at ASC, rowid ASC",
                (conv_id,),
            ).fetchall()
        result = dict(conv)
        parsed_msgs: list[dict[str, Any]] = []
        for m in msgs:
            d = dict(m)
            d["matched"] = None if d["matched"] is None else bool(d["matched"])
            d["intelligence"] = json.loads(d.pop("intelligence_json") or "null")
            parsed_msgs.append(d)
        result["messages"] = parsed_msgs
        return result

    def rename_conversation(self, conv_id: str, title: str) -> Optional[dict[str, Any]]:
        now = utc_now_iso()
        with self.connect() as conn:
            cur = conn.execute(
                "UPDATE conversations SET title = ?, updated_at = ? WHERE id = ?",
                (title.strip(), now, conv_id),
            )
            if cur.rowcount == 0:
                return None
            row = conn.execute("SELECT * FROM conversations WHERE id = ?", (conv_id,)).fetchone()
        return dict(row)

    def delete_conversation(self, conv_id: str) -> bool:
        with self.connect() as conn:
            cur = conn.execute("DELETE FROM conversations WHERE id = ?", (conv_id,))
        return cur.rowcount > 0

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        matched: Optional[bool] = None,
        matched_faq_id: Optional[str] = None,
        matched_faq_question: Optional[str] = None,
        matched_category: Optional[str] = None,
        knowledge_source: Optional[str] = None,
        semantic_score: Optional[float] = None,
        keyword_score: Optional[float] = None,
        hybrid_score: Optional[float] = None,
        threshold_applied: Optional[float] = None,
        latency_ms: Optional[float] = None,
        detected_language: Optional[str] = None,
        intelligence: Optional[dict[str, Any]] = None,
        auto_title_if_first: Optional[str] = None,
    ) -> dict[str, Any]:
        now = utc_now_iso()
        msg_id = f"msg-{uuid.uuid4().hex[:12]}"
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO messages(
                    id, conversation_id, role, content, matched, matched_faq_id,
                    matched_faq_question, matched_category, knowledge_source,
                    semantic_score, keyword_score, hybrid_score, threshold_applied,
                    latency_ms, detected_language, intelligence_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    msg_id,
                    conversation_id,
                    role,
                    content,
                    None if matched is None else (1 if matched else 0),
                    matched_faq_id,
                    matched_faq_question,
                    matched_category,
                    knowledge_source,
                    semantic_score,
                    keyword_score,
                    hybrid_score,
                    threshold_applied,
                    latency_ms,
                    detected_language,
                    json.dumps(intelligence) if intelligence is not None else None,
                    now,
                ),
            )
            if auto_title_if_first:
                conn.execute(
                    "UPDATE conversations SET title = ?, updated_at = ? WHERE id = ? AND title = 'New Conversation'",
                    (auto_title_if_first[:64], now, conversation_id),
                )
            else:
                conn.execute("UPDATE conversations SET updated_at = ? WHERE id = ?", (now, conversation_id))
            row = conn.execute("SELECT * FROM messages WHERE id = ?", (msg_id,)).fetchone()
        d = dict(row)
        d["matched"] = None if d["matched"] is None else bool(d["matched"])
        d["intelligence"] = json.loads(d.pop("intelligence_json") or "null")
        return d

    def get_message(self, msg_id: str) -> Optional[dict[str, Any]]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM messages WHERE id = ?", (msg_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        d["matched"] = None if d["matched"] is None else bool(d["matched"])
        d["intelligence"] = json.loads(d.pop("intelligence_json") or "null")
        return d

    def update_assistant_message(
        self,
        msg_id: str,
        content: str,
        matched: bool,
        matched_faq_id: Optional[str],
        matched_faq_question: Optional[str],
        matched_category: Optional[str],
        knowledge_source: Optional[str],
        semantic_score: float,
        keyword_score: float,
        hybrid_score: float,
        threshold_applied: float,
        latency_ms: float,
        detected_language: str,
        intelligence: dict[str, Any],
    ) -> Optional[dict[str, Any]]:
        now = utc_now_iso()
        with self.connect() as conn:
            cur = conn.execute(
                """
                UPDATE messages SET
                    content = ?,
                    matched = ?,
                    matched_faq_id = ?,
                    matched_faq_question = ?,
                    matched_category = ?,
                    knowledge_source = ?,
                    semantic_score = ?,
                    keyword_score = ?,
                    hybrid_score = ?,
                    threshold_applied = ?,
                    latency_ms = ?,
                    detected_language = ?,
                    intelligence_json = ?,
                    feedback = NULL,
                    feedback_note = NULL,
                    feedback_at = NULL
                WHERE id = ? AND role = 'assistant'
                """,
                (
                    content,
                    1 if matched else 0,
                    matched_faq_id,
                    matched_faq_question,
                    matched_category,
                    knowledge_source,
                    semantic_score,
                    keyword_score,
                    hybrid_score,
                    threshold_applied,
                    latency_ms,
                    detected_language,
                    json.dumps(intelligence),
                    msg_id,
                ),
            )
            if cur.rowcount == 0:
                return None
            conn.execute(
                "UPDATE conversations SET updated_at = ? WHERE id = (SELECT conversation_id FROM messages WHERE id = ?)",
                (now, msg_id),
            )
        return self.get_message(msg_id)

    def get_preceding_user_message(self, conversation_id: str, assistant_msg_id: str) -> Optional[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM messages WHERE conversation_id = ? ORDER BY created_at ASC, rowid ASC",
                (conversation_id,),
            ).fetchall()
        prev_user = None
        for r in rows:
            if r["id"] == assistant_msg_id:
                return dict(prev_user) if prev_user else None
            if r["role"] == "user":
                prev_user = r
        return None

    def set_message_feedback(self, msg_id: str, feedback: Optional[str], note: Optional[str] = None) -> Optional[dict[str, Any]]:
        now = utc_now_iso()
        with self.connect() as conn:
            cur = conn.execute(
                "UPDATE messages SET feedback = ?, feedback_note = ?, feedback_at = ? WHERE id = ? AND role = 'assistant'",
                (feedback, note, now if feedback else None, msg_id),
            )
            if cur.rowcount == 0:
                return None
            conn.execute("UPDATE query_logs SET feedback = ? WHERE message_id = ?", (feedback, msg_id))
        return self.get_message(msg_id)

    def list_feedback_entries(self, filter_type: Optional[str] = None) -> list[dict[str, Any]]:
        query = """
            SELECT m.id, m.conversation_id, m.matched_faq_id, m.matched_faq_question,
                   m.matched_category, m.semantic_score, m.hybrid_score, m.feedback,
                   m.feedback_note, m.feedback_at, m.created_at,
                   (SELECT u.content FROM messages u
                    WHERE u.conversation_id = m.conversation_id AND u.role = 'user' AND u.rowid < m.rowid
                    ORDER BY u.rowid DESC LIMIT 1) AS user_question
            FROM messages m
            WHERE m.role = 'assistant' AND m.feedback IS NOT NULL
        """
        params: list[Any] = []
        if filter_type in {"up", "down"}:
            query += " AND m.feedback = ?"
            params.append(filter_type)
        query += " ORDER BY m.feedback_at DESC"
        with self.connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]

    # ------------------------------------------------------------------
    # Query Logs & Real Analytics
    # ------------------------------------------------------------------
    def log_query(
        self,
        question: str,
        matched: bool,
        faq_id: Optional[str],
        faq_question: Optional[str],
        category: Optional[str],
        semantic_score: float,
        keyword_score: float,
        hybrid_score: float,
        latency_ms: float,
        detected_language: str,
        message_id: Optional[str] = None,
    ) -> str:
        now = utc_now_iso()
        log_id = f"qlog-{uuid.uuid4().hex[:12]}"
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO query_logs(
                    id, question, matched, faq_id, faq_question, category,
                    semantic_score, keyword_score, hybrid_score, latency_ms,
                    detected_language, feedback, message_id, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?)
                """,
                (
                    log_id,
                    question,
                    1 if matched else 0,
                    faq_id,
                    faq_question,
                    category,
                    semantic_score,
                    keyword_score,
                    hybrid_score,
                    latency_ms,
                    detected_language,
                    message_id,
                    now,
                ),
            )
        return log_id

    def get_analytics(self, days: int = 30) -> dict[str, Any]:
        """Compute 100% real analytics directly from query_logs and messages."""
        cutoff = ""
        params: list[Any] = []
        if days > 0:
            cutoff_dt = datetime.now(timezone.utc) - timedelta(days=days)
            cutoff = " WHERE created_at >= ?"
            params.append(cutoff_dt.strftime("%Y-%m-%dT%H:%M:%SZ"))

        with self.connect() as conn:
            summary_row = conn.execute(
                f"""
                SELECT
                    COUNT(*) AS total_questions,
                    COALESCE(SUM(CASE WHEN matched = 1 THEN 1 ELSE 0 END), 0) AS matched_questions,
                    COALESCE(SUM(CASE WHEN matched = 0 THEN 1 ELSE 0 END), 0) AS unanswered_questions,
                    AVG(semantic_score) AS avg_semantic_score,
                    AVG(latency_ms) AS avg_latency_ms,
                    SUM(CASE WHEN feedback = 'up' THEN 1 ELSE 0 END) AS thumbs_up,
                    SUM(CASE WHEN feedback = 'down' THEN 1 ELSE 0 END) AS thumbs_down
                FROM query_logs
                {cutoff}
                """,
                params,
            ).fetchone()

            top_faqs = conn.execute(
                f"""
                SELECT faq_id, faq_question, category, COUNT(*) AS count, AVG(semantic_score) AS avg_score
                FROM query_logs
                {cutoff + ' AND' if cutoff else ' WHERE'} matched = 1 AND faq_id IS NOT NULL
                GROUP BY faq_id, faq_question, category
                ORDER BY count DESC, avg_score DESC
                LIMIT 8
                """,
                params,
            ).fetchall()

            popular_categories = conn.execute(
                f"""
                SELECT category, COUNT(*) AS count, AVG(semantic_score) AS avg_score
                FROM query_logs
                {cutoff + ' AND' if cutoff else ' WHERE'} matched = 1 AND category IS NOT NULL
                GROUP BY category
                ORDER BY count DESC
                """,
                params,
            ).fetchall()

            volume_rows = conn.execute(
                f"""
                SELECT substr(created_at, 1, 10) AS date,
                       COUNT(*) AS total,
                       SUM(CASE WHEN matched = 1 THEN 1 ELSE 0 END) AS matched,
                       SUM(CASE WHEN matched = 0 THEN 1 ELSE 0 END) AS unanswered,
                       AVG(latency_ms) AS avg_latency
                FROM query_logs
                {cutoff}
                GROUP BY substr(created_at, 1, 10)
                ORDER BY date ASC
                """,
                params,
            ).fetchall()

            lang_rows = conn.execute(
                f"""
                SELECT detected_language AS language, COUNT(*) AS count
                FROM query_logs
                {cutoff}
                GROUP BY detected_language
                ORDER BY count DESC
                """,
                params,
            ).fetchall()

            open_gaps_count = conn.execute(
                "SELECT COUNT(*) FROM unanswered_questions WHERE status = 'open'"
            ).fetchone()[0]

        total = int(summary_row["total_questions"] or 0)
        matched = int(summary_row["matched_questions"] or 0)
        unanswered = int(summary_row["unanswered_questions"] or 0)
        up = int(summary_row["thumbs_up"] or 0)
        down = int(summary_row["thumbs_down"] or 0)
        rated = up + down

        return {
            "total_questions": total,
            "matched_questions": matched,
            "unanswered_questions": unanswered,
            "match_rate": round((matched / total) * 100.0, 1) if total > 0 else None,
            "avg_semantic_score": round(float(summary_row["avg_semantic_score"]), 4) if summary_row["avg_semantic_score"] is not None else None,
            "avg_latency_ms": round(float(summary_row["avg_latency_ms"]), 2) if summary_row["avg_latency_ms"] is not None else None,
            "thumbs_up": up,
            "thumbs_down": down,
            "satisfaction_rate": round((up / rated) * 100.0, 1) if rated > 0 else None,
            "open_knowledge_gaps": int(open_gaps_count),
            "top_faqs": [
                {
                    "faq_id": r["faq_id"],
                    "question": r["faq_question"],
                    "category": r["category"],
                    "count": int(r["count"]),
                    "avg_semantic_score": round(float(r["avg_score"]), 4),
                }
                for r in top_faqs
            ],
            "popular_categories": [
                {
                    "category": r["category"],
                    "count": int(r["count"]),
                    "avg_semantic_score": round(float(r["avg_score"]), 4),
                }
                for r in popular_categories
            ],
            "volume_over_time": [
                {
                    "date": r["date"],
                    "total": int(r["total"]),
                    "matched": int(r["matched"]),
                    "unanswered": int(r["unanswered"]),
                    "avg_latency_ms": round(float(r["avg_latency"]), 2),
                }
                for r in volume_rows
            ],
            "language_distribution": [dict(r) for r in lang_rows],
        }

    # ------------------------------------------------------------------
    # Knowledge Gaps (Unanswered Questions)
    # ------------------------------------------------------------------
    def record_unanswered_question(
        self,
        question: str,
        normalized_question: str,
        detected_language: str,
        best_candidate_faq_id: Optional[str],
        best_candidate_question: Optional[str],
        best_score: float,
        threshold_applied: float,
        embedding: list[float],
        conversation_id: Optional[str] = None,
    ) -> dict[str, Any]:
        now = utc_now_iso()
        norm_clean = normalized_question.strip()
        emb_blob = np.asarray(embedding, dtype=np.float32).tobytes() if embedding else None
        with self.connect() as conn:
            # Avoid duplicate open gap records for the same normalized question in the same conversation
            if conversation_id:
                existing = conn.execute(
                    "SELECT * FROM unanswered_questions WHERE status = 'open' AND conversation_id = ? AND LOWER(normalized_question) = LOWER(?)",
                    (conversation_id, norm_clean),
                ).fetchone()
                if existing:
                    return self._row_to_gap(existing, include_embedding=False)

            gap_id = f"gap-{uuid.uuid4().hex[:12]}"
            conn.execute(
                """
                INSERT INTO unanswered_questions(
                    id, question, normalized_question, detected_language,
                    best_candidate_faq_id, best_candidate_question, best_score,
                    threshold_applied, embedding_blob, status, conversation_id, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'open', ?, ?)
                """,
                (
                    gap_id,
                    question.strip(),
                    norm_clean,
                    detected_language,
                    best_candidate_faq_id,
                    best_candidate_question,
                    best_score,
                    threshold_applied,
                    emb_blob,
                    conversation_id,
                    now,
                ),
            )
            row = conn.execute("SELECT * FROM unanswered_questions WHERE id = ?", (gap_id,)).fetchone()
        return self._row_to_gap(row, include_embedding=False)

    @staticmethod
    def _row_to_gap(row: sqlite3.Row, include_embedding: bool = False) -> dict[str, Any]:
        d = dict(row)
        blob = d.pop("embedding_blob", None)
        if include_embedding:
            d["embedding"] = np.frombuffer(blob, dtype=np.float32).tolist() if blob else None
        return d

    def list_unanswered_questions(
        self, status_filter: Optional[str] = "open", include_embedding: bool = False
    ) -> list[dict[str, Any]]:
        query = "SELECT * FROM unanswered_questions"
        params: list[Any] = []
        if status_filter and status_filter != "all":
            query += " WHERE status = ?"
            params.append(status_filter)
        query += " ORDER BY created_at DESC"
        with self.connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._row_to_gap(r, include_embedding=include_embedding) for r in rows]

    def resolve_unanswered_questions(
        self, gap_ids: list[str], status_value: str = "resolved", resolved_faq_id: Optional[str] = None
    ) -> int:
        if not gap_ids:
            return 0
        now = utc_now_iso()
        placeholders = ",".join("?" for _ in gap_ids)
        with self.connect() as conn:
            cur = conn.execute(
                f"UPDATE unanswered_questions SET status = ?, resolved_faq_id = ?, resolved_at = ? WHERE id IN ({placeholders})",
                [status_value, resolved_faq_id, now, *gap_ids],
            )
        return cur.rowcount

    def delete_unanswered_question(self, gap_id: str) -> bool:
        with self.connect() as conn:
            cur = conn.execute("DELETE FROM unanswered_questions WHERE id = ?", (gap_id,))
        return cur.rowcount > 0

    # ------------------------------------------------------------------
    # Evaluation Test Cases (AI Testing Playground)
    # ------------------------------------------------------------------
    def list_eval_cases(self) -> list[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute("SELECT * FROM evaluation_cases ORDER BY id ASC").fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["should_match"] = bool(d["should_match"])
            out.append(d)
        return out

    def create_eval_case(
        self, query: str, expected_faq_id: Optional[str], should_match: bool, language: str = "en", tag: str = "custom"
    ) -> dict[str, Any]:
        now = utc_now_iso()
        case_id = f"eval-{uuid.uuid4().hex[:8]}"
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO evaluation_cases(id, query, expected_faq_id, should_match, language, tag, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (case_id, query.strip(), expected_faq_id, 1 if should_match else 0, language, tag, now),
            )
            row = conn.execute("SELECT * FROM evaluation_cases WHERE id = ?", (case_id,)).fetchone()
        d = dict(row)
        d["should_match"] = bool(d["should_match"])
        return d

    def delete_eval_case(self, case_id: str) -> bool:
        with self.connect() as conn:
            cur = conn.execute("DELETE FROM evaluation_cases WHERE id = ?", (case_id,))
        return cur.rowcount > 0
