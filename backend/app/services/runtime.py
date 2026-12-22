"""Runtime state container tying SQLite persistence with SemanticFAQEngine."""

from __future__ import annotations

import threading
from typing import Any

from app.db import Database
from app.nlp.engine import SemanticFAQEngine


class AskoraRuntime:
    """Thread-safe singleton coordinator for DB and live semantic index."""

    def __init__(self, db: Database | None = None, engine: SemanticFAQEngine | None = None) -> None:
        self.db = db or Database()
        self.engine = engine or SemanticFAQEngine()
        self._lock = threading.RLock()
        self.last_index_stats: dict[str, Any] = {}

    def sync_index(self, force_recompute: bool = False) -> dict[str, Any]:
        with self._lock:
            if force_recompute:
                self.db.clear_embedding_cache()
            faqs = self.db.list_faqs()
            # Build a complete snapshot before publishing it to concurrent readers.
            next_engine = SemanticFAQEngine(self.engine.model_name)
            next_engine.model = self.engine.model
            next_engine.model_dim = self.engine.model_dim
            next_engine.cross_encoder = self.engine.cross_encoder
            next_engine.cross_encoder_attempted = self.engine.cross_encoder_attempted
            stats = next_engine.build_index(
                faq_records=faqs,
                cached_lookup=self.db.get_cached_embedding,
                cache_writer=self.db.save_cached_embedding,
                force_recompute=force_recompute,
            )
            self.engine = next_engine
            self.last_index_stats = stats
            return stats


_runtime: AskoraRuntime | None = None


def get_runtime() -> AskoraRuntime:
    global _runtime
    if _runtime is None:
        _runtime = AskoraRuntime()
    return _runtime


def set_runtime(rt: AskoraRuntime) -> None:
    global _runtime
    _runtime = rt
