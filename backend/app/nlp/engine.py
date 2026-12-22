"""Semantic + Hybrid FAQ Retrieval Engine powered by intfloat/multilingual-e5-small, NLTK, and BM25."""

from __future__ import annotations

import hashlib
import logging
import math
import time
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any, Callable, Optional

import numpy as np
from sentence_transformers import CrossEncoder, SentenceTransformer

from app.core.config import EMBEDDING_MODEL_NAME
from app.nlp.preprocessor import NLPPreprocessor, NLPTrace

logger = logging.getLogger(__name__)
CROSS_ENCODER_MODEL_NAME = "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"


def question_key(text: str) -> str:
    """Normalize typography while preserving meaningful codes and operators."""
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split()).rstrip(" ?!.।")


def faq_content_hash(faq: dict, model_name: str = EMBEDDING_MODEL_NAME) -> str:
    """Compute deterministic SHA-256 fingerprint of an FAQ's indexable fields."""
    payload = "||".join(
        [
            model_name,
            faq.get("category", ""),
            faq.get("question", ""),
            "|".join(faq.get("keywords", [])),
            "|".join(faq.get("variations", [])),
        ]
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


@dataclass
class IndexedFAQ:
    id: str
    category: str
    question: str
    answer: str
    keywords: list[str]
    variations: list[str]
    source: str
    is_demo: bool
    is_verified: bool
    language: str
    content_hash: str
    header_tokens: Counter
    body_tokens: Counter
    all_lexical_bag: set[str]


class SemanticFAQEngine:
    """Local hybrid semantic + keyword FAQ engine with cached embeddings."""

    def __init__(self, model_name: str = EMBEDDING_MODEL_NAME) -> None:
        self.model_name = model_name
        self.preprocessor = NLPPreprocessor()
        self.model: Optional[SentenceTransformer] = None
        self.cross_encoder: Optional[CrossEncoder] = None
        self.cross_encoder_attempted: bool = False
        self.model_dim: int = 384

        self.faqs: list[IndexedFAQ] = []
        self.faq_by_id: dict[str, IndexedFAQ] = {}
        self.faq_idx_by_id: dict[str, int] = {}

        # Passage-level normalized embedding matrix (N_passages x D)
        self.passage_matrix: Optional[np.ndarray] = None
        self.passage_faq_indices: list[int] = []
        self.passage_labels: list[str] = []  # e.g. "canonical", "variation: ...", "category_context"

        # BM25 lexical structures
        self.idf: dict[str, float] = {}
        self.avg_doc_len: float = 1.0
        self.doc_lengths: list[float] = []
        self.doc_term_freqs: list[dict[str, float]] = []

        self.last_indexed_at: Optional[str] = None
        self.cache_hits: int = 0
        self.cache_misses: int = 0

    def ensure_model_loaded(self) -> SentenceTransformer:
        """Load local sentence-transformer model once and keep it warm in memory."""
        if self.model is not None:
            return self.model

        t0 = time.perf_counter()
        try:
            self.model = SentenceTransformer(self.model_name, local_files_only=True)
            logger.info("Loaded cached local embedding model '%s' in %.2fs", self.model_name, time.perf_counter() - t0)
        except Exception as exc:
            logger.warning("Local-only model load failed (%s); attempting standard HuggingFace load...", exc)
            self.model = SentenceTransformer(self.model_name)

        get_dim = getattr(self.model, "get_embedding_dimension", None) or getattr(
            self.model, "get_sentence_embedding_dimension", None
        )
        dim = get_dim() if callable(get_dim) else None
        if dim:
            self.model_dim = int(dim)
        # Pre-warm local cross-encoder so first Hindi/Gujarati query has zero cold-load latency
        self.ensure_cross_encoder_loaded()
        return self.model

    def ensure_cross_encoder_loaded(self) -> Optional[CrossEncoder]:
        """Lazily load local multilingual cross-encoder for cross-lingual OOD verification."""
        if self.cross_encoder is not None:
            return self.cross_encoder
        if self.cross_encoder_attempted:
            return None
        self.cross_encoder_attempted = True
        try:
            self.cross_encoder = CrossEncoder(CROSS_ENCODER_MODEL_NAME, local_files_only=True)
            logger.info("Loaded cached local cross-encoder '%s'", CROSS_ENCODER_MODEL_NAME)
        except Exception as exc:
            logger.info("Cross-encoder unavailable locally (%s); skipping cross-encoder gate.", exc)
            self.cross_encoder = None
        return self.cross_encoder

    def encode_passages(self, texts: list[str]) -> np.ndarray:
        """Encode passages using E5 passage prefix and L2 normalization."""
        model = self.ensure_model_loaded()
        prefixed = [f"passage: {t}" for t in texts]
        emb = model.encode(prefixed, normalize_embeddings=True, batch_size=64, show_progress_bar=False)
        return np.asarray(emb, dtype=np.float32)

    def encode_query(self, text: str) -> np.ndarray:
        """Encode user query using E5 query prefix and L2 normalization."""
        model = self.ensure_model_loaded()
        emb = model.encode([f"query: {text}"], normalize_embeddings=True, show_progress_bar=False)
        return np.asarray(emb[0], dtype=np.float32)

    @staticmethod
    def _build_passage_specs(faq: dict) -> list[tuple[str, str]]:
        """Build passage texts and human-readable labels for an FAQ."""
        specs: list[tuple[str, str]] = []
        kw_str = ", ".join(faq.get("keywords", []))
        cat = faq.get("category", "")
        q = faq.get("question", "")
        specs.append((f"{cat} — {q} (Keywords: {kw_str})" if kw_str else f"{cat} — {q}", "Canonical + Keywords"))
        specs.append((q, "Canonical Question"))
        for var in faq.get("variations", []):
            v_clean = var.strip()
            if v_clean:
                specs.append((v_clean, f"Variation: {v_clean}"))
        return specs

    def build_index(
        self,
        faq_records: list[dict],
        cached_lookup: Optional[Callable[[str, str], Optional[np.ndarray]]] = None,
        cache_writer: Optional[Callable[[str, str, np.ndarray], None]] = None,
        force_recompute: bool = False,
    ) -> dict[str, Any]:
        """Build semantic vector matrix + BM25 index, leveraging SQLite embedding cache."""
        t0 = time.perf_counter()
        self.ensure_model_loaded()

        # Refresh domain spellcheck vocabulary from all current KB records (including answers)
        vocab_texts: list[str] = []
        for f in faq_records:
            vocab_texts.append(
                " ".join(
                    [
                        f.get("category", ""),
                        f.get("question", ""),
                        " ".join(f.get("keywords", [])),
                        " ".join(f.get("variations", [])),
                        f.get("answer", "")[:800],
                    ]
                )
            )
        self.preprocessor.update_domain_vocabulary(vocab_texts)

        self.faqs = []
        self.faq_by_id = {}
        self.faq_idx_by_id = {}
        self.passage_faq_indices = []
        self.passage_labels = []
        all_passage_vectors: list[np.ndarray] = []

        to_encode_texts: list[str] = []
        to_encode_meta: list[tuple[int, str, list[tuple[str, str]], int]] = []  # (faq_idx, content_hash, specs, start_pos)
        per_faq_vectors: dict[int, np.ndarray] = {}

        cache_hits = 0
        cache_misses = 0

        for idx, f in enumerate(faq_records):
            c_hash = faq_content_hash(f, self.model_name)
            specs = self._build_passage_specs(f)

            # Build lexical representation for BM25 + keyword overlap
            header_text = " ".join(
                [f.get("category", ""), f.get("question", ""), " ".join(f.get("keywords", [])), " ".join(f.get("variations", []))]
            )
            header_bag = self.preprocessor.document_lexical_tokens(header_text)
            body_bag = self.preprocessor.document_lexical_tokens(f.get("answer", "")[:600])

            # Count tokens with field boost (header 2.5x, body 1.0x)
            h_tokens = self.preprocessor.preprocess(header_text, apply_spellcheck=False)
            b_tokens = self.preprocessor.preprocess(f.get("answer", "")[:600], apply_spellcheck=False)

            header_counter = Counter(h_tokens.lemmas + h_tokens.stems + h_tokens.filtered_tokens)
            for item in h_tokens.expanded_abbreviations:
                for w in item["expanded"].split():
                    if w not in self.preprocessor.stopwords:
                        header_counter[w] += 1

            body_counter = Counter(b_tokens.lemmas + b_tokens.stems)

            indexed = IndexedFAQ(
                id=f["id"],
                category=f["category"],
                question=f["question"],
                answer=f["answer"],
                keywords=list(f.get("keywords", [])),
                variations=list(f.get("variations", [])),
                source=f.get("source", ""),
                is_demo=bool(f.get("is_demo", True)),
                is_verified=bool(f.get("is_verified", False)),
                language=f.get("language", "en"),
                content_hash=c_hash,
                header_tokens=header_counter,
                body_tokens=body_counter,
                all_lexical_bag=header_bag | body_bag,
            )
            self.faqs.append(indexed)
            self.faq_by_id[indexed.id] = indexed
            self.faq_idx_by_id[indexed.id] = idx

            cached = None if (force_recompute or cached_lookup is None) else cached_lookup(indexed.id, c_hash)
            if cached is not None and cached.shape == (len(specs), self.model_dim):
                per_faq_vectors[idx] = cached
                cache_hits += 1
            else:
                start_pos = len(to_encode_texts)
                for p_text, _ in specs:
                    to_encode_texts.append(p_text)
                to_encode_meta.append((idx, c_hash, specs, start_pos))
                cache_misses += 1

        if to_encode_texts:
            encoded_all = self.encode_passages(to_encode_texts)
            for idx, c_hash, specs, start_pos in to_encode_meta:
                chunk = encoded_all[start_pos : start_pos + len(specs)]
                per_faq_vectors[idx] = chunk
                if cache_writer is not None:
                    cache_writer(self.faqs[idx].id, c_hash, chunk)

        for idx, indexed in enumerate(self.faqs):
            specs = self._build_passage_specs(
                {
                    "category": indexed.category,
                    "question": indexed.question,
                    "keywords": indexed.keywords,
                    "variations": indexed.variations,
                }
            )
            vecs = per_faq_vectors[idx]
            all_passage_vectors.append(vecs)
            for _, label in specs:
                self.passage_faq_indices.append(idx)
                self.passage_labels.append(label)

        if all_passage_vectors:
            self.passage_matrix = np.vstack(all_passage_vectors).astype(np.float32)
        else:
            self.passage_matrix = np.zeros((0, self.model_dim), dtype=np.float32)

        self._build_bm25_index()
        self.cache_hits = cache_hits
        self.cache_misses = cache_misses
        self.last_indexed_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return {
            "total_faqs": len(self.faqs),
            "total_passages": len(self.passage_faq_indices),
            "cache_hits": cache_hits,
            "cache_misses": cache_misses,
            "rebuild_ms": elapsed_ms,
            "model_name": self.model_name,
            "embedding_dim": self.model_dim,
            "last_indexed_at": self.last_indexed_at,
        }

    def _build_bm25_index(self) -> None:
        """Compute BM25 weighted field term frequencies and IDF across all indexed FAQs."""
        n_docs = len(self.faqs)
        self.doc_term_freqs = []
        self.doc_lengths = []
        df: Counter = Counter()

        for faq in self.faqs:
            weighted_tf: dict[str, float] = {}
            for term, count in faq.header_tokens.items():
                weighted_tf[term] = weighted_tf.get(term, 0.0) + min(count, 4) * 2.5
            for term, count in faq.body_tokens.items():
                weighted_tf[term] = weighted_tf.get(term, 0.0) + min(count, 3) * 1.0
            for kw in faq.keywords:
                for w in kw.lower().split():
                    if w not in self.preprocessor.stopwords:
                        weighted_tf[w] = weighted_tf.get(w, 0.0) + 3.0

            self.doc_term_freqs.append(weighted_tf)
            self.doc_lengths.append(sum(weighted_tf.values()) or 1.0)
            for term in weighted_tf:
                df[term] += 1

        self.avg_doc_len = (sum(self.doc_lengths) / n_docs) if n_docs > 0 else 1.0
        self.idf = {
            term: math.log(1.0 + (n_docs - freq + 0.5) / (freq + 0.5))
            for term, freq in df.items()
        }

    def _score_keywords_for_query(self, trace: NLPTrace) -> tuple[list[float], list[list[str]]]:
        """Compute normalized BM25 + token coverage keyword score in [0, 1] per FAQ."""
        n_docs = len(self.faqs)
        if n_docs == 0:
            return [], []

        # Exclude generic question words from BM25 overlap penalty so domain terms dominate
        wh_words = {"how", "what", "when", "where", "why", "which", "who", "whom"}
        if trace.detected_language != "en":
            # Only look for exact numeric/acronym ASCII hits in non-English queries
            ascii_tokens = [t for t in trace.tokens if t.isascii() and len(t) >= 2]
            if not ascii_tokens:
                return [0.0] * n_docs, [[] for _ in range(n_docs)]
            query_terms = ascii_tokens
            display_tokens = ascii_tokens
        else:
            filtered_domain = [t for t in trace.filtered_tokens if t not in wh_words]
            if not filtered_domain:
                filtered_domain = list(trace.filtered_tokens)
            raw_q_terms = list(dict.fromkeys(filtered_domain + trace.lemmas + trace.stems))
            raw_q_terms = [t for t in raw_q_terms if t not in wh_words] or raw_q_terms
            for item in trace.expanded_abbreviations:
                for w in item["expanded"].split():
                    if w not in self.preprocessor.stopwords and w not in wh_words and w not in raw_q_terms:
                        raw_q_terms.append(w)
            query_terms = raw_q_terms
            display_tokens = list(dict.fromkeys(filtered_domain))

        if not query_terms:
            return [0.0] * n_docs, [[] for _ in range(n_docs)]

        k1 = 1.4
        b = 0.65
        bm25_scores = [0.0] * n_docs
        matched_terms_list: list[list[str]] = [[] for _ in range(n_docs)]

        # Unknown/OOV query terms represent entities absent from the KB and should carry max IDF
        oov_idf = math.log(1.0 + (n_docs + 0.5) / 0.5)
        max_possible = sum(
            self.idf.get(t, oov_idf) * (k1 + 1.0)
            for t in (display_tokens or query_terms)
        )
        max_possible = max(max_possible, 1e-6)

        for i in range(n_docs):
            tf_map = self.doc_term_freqs[i]
            dl = self.doc_lengths[i]
            doc_score = 0.0
            hits: set[str] = set()

            for term in query_terms:
                tf = tf_map.get(term, 0.0)
                if tf > 0.0:
                    idf = self.idf.get(term, 0.5)
                    denom = tf + k1 * (1.0 - b + b * (dl / self.avg_doc_len))
                    doc_score += idf * ((tf * (k1 + 1.0)) / max(denom, 1e-6))

            # Collect human-readable matching keywords
            faq_bag = self.faqs[i].all_lexical_bag
            faq_keywords_lower = [k.lower() for k in self.faqs[i].keywords]
            forms = dict(zip(trace.filtered_tokens, zip(trace.lemmas, trace.stems)))
            for tok in display_tokens:
                lemma, stem = forms.get(tok, (tok, tok))
                if tok in faq_bag or lemma in faq_bag or stem in faq_bag:
                    hits.add(tok)
            coverage = len(hits) / len(display_tokens) if display_tokens else 0.0
            # Also highlight explicit FAQ keyword tags that appeared
            q_joined = trace.expanded_query.lower()
            for kw in faq_keywords_lower:
                if kw and f" {kw} " in f" {q_joined} ":
                    hits.add(kw)

            bm25_norm = min(1.0, doc_score / (max_possible * 1.15))
            combined_kw = min(1.0, 0.65 * bm25_norm + 0.35 * coverage)
            bm25_scores[i] = round(float(combined_kw), 4)
            matched_terms_list[i] = sorted(hits)

        return bm25_scores, matched_terms_list

    def search(
        self,
        query: str,
        threshold: float = 0.80,
        top_k: int = 5,
        category_filter: Optional[str] = None,
        enable_spellcheck: bool = True,
        enable_abbreviations: bool = True,
    ) -> dict[str, Any]:
        """Run full NLP preprocessing + semantic vector search + BM25 hybrid ranking."""
        t0 = time.perf_counter()
        trace = self.preprocessor.preprocess(
            query,
            apply_spellcheck=enable_spellcheck,
            apply_abbreviations=enable_abbreviations,
        )

        if not self.faqs or self.passage_matrix is None or self.passage_matrix.shape[0] == 0:
            latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            return {
                "query": query,
                "matched": False,
                "ambiguous": False,
                "disambiguation_options": [],
                "cross_encoder_score": None,
                "best_match": None,
                "candidates": [],
                "semantic_top": [],
                "keyword_top": [],
                "related_questions": [],
                "follow_up_suggestions": [],
                "nlp_trace": trace.to_dict(),
                "threshold_requested": round(threshold, 4),
                "threshold_applied": round(threshold, 4),
                "scoring_mode": "empty_index",
                "latency_ms": latency_ms,
                "query_embedding": [],
            }

        # Encode query: use expanded corrected query for English; original normalized script for hi/gu
        if trace.detected_language == "en":
            q_text = trace.expanded_query or trace.corrected_query or trace.normalized_query
        else:
            q_text = trace.normalized_query

        q_emb = self.encode_query(q_text)
        # If English query had typos or expansions, also compare pure corrected_query and take max similarity per passage
        if trace.detected_language == "en" and trace.corrected_query and trace.corrected_query != q_text:
            q_emb_clean = self.encode_query(trace.corrected_query)
            sims_exp = self.passage_matrix @ q_emb
            sims_clean = self.passage_matrix @ q_emb_clean
            sims = np.maximum(sims_exp, sims_clean)
        else:
            sims = self.passage_matrix @ q_emb

        # Aggregate max cosine similarity and winning variation per FAQ
        n_faqs = len(self.faqs)
        best_sem_score = [0.0] * n_faqs
        best_sem_label = ["Canonical Question"] * n_faqs

        for p_idx, score in enumerate(sims):
            f_idx = self.passage_faq_indices[p_idx]
            s_val = float(score)
            if s_val > best_sem_score[f_idx]:
                best_sem_score[f_idx] = s_val
                best_sem_label[f_idx] = self.passage_labels[p_idx]

        kw_scores, matched_terms_list = self._score_keywords_for_query(trace)

        is_multilingual = trace.detected_language in {"hi", "gu"}
        oov_penalty = 0.06 if (not is_multilingual and trace.foreign_oov_tokens) else 0.0
        if is_multilingual:
            # Cross-lingual queries lack English BM25 overlap; score on E5 cosine + cross-encoder gate
            scoring_mode = "cross_lingual_semantic_ce"
            threshold_applied = min(0.95, round(threshold + 0.03, 4))
        else:
            scoring_mode = "hybrid_semantic_bm25"
            threshold_applied = round(threshold, 4)

        key = question_key(query)
        candidates_all: list[dict[str, Any]] = []
        for idx, faq in enumerate(self.faqs):
            if category_filter and faq.category.lower() != category_filter.lower():
                continue

            sem_s = round(max(0.0, min(1.0, best_sem_score[idx])), 4)
            kw_s = round(max(0.0, min(1.0, kw_scores[idx])), 4)
            if is_multilingual:
                hyb_s = sem_s
            else:
                hyb_s = round(max(0.0, min(1.0, 0.88 * sem_s + 0.12 * kw_s - oov_penalty)), 4)

            # A saved question takes priority over approximate neighbours.
            # Preserve raw cosine and BM25 scores for inspection.
            if key and key == question_key(faq.question):
                hyb_s = 1.0
                best_sem_label[idx] = "Exact question"

            candidates_all.append(
                {
                    "faq_id": faq.id,
                    "category": faq.category,
                    "question": faq.question,
                    "answer": faq.answer,
                    "keywords": faq.keywords,
                    "variations": faq.variations,
                    "source": faq.source,
                    "is_demo": faq.is_demo,
                    "is_verified": faq.is_verified,
                    "semantic_score": sem_s,
                    "keyword_score": kw_s,
                    "hybrid_score": hyb_s,
                    "matched_variation": best_sem_label[idx],
                    "matching_keywords": matched_terms_list[idx],
                }
            )

        candidates_hybrid = sorted(candidates_all, key=lambda x: (x["hybrid_score"], x["semantic_score"]), reverse=True)
        candidates_semantic = sorted(candidates_all, key=lambda x: x["semantic_score"], reverse=True)
        candidates_keyword = sorted(candidates_all, key=lambda x: (x["keyword_score"], x["semantic_score"]), reverse=True)

        best = candidates_hybrid[0] if candidates_hybrid else None
        matched = bool(best and best["hybrid_score"] >= threshold_applied)

        cross_encoder_score: Optional[float] = None
        if best and best["matched_variation"] == "Exact question":
            scoring_mode = "exact_question"
        elif is_multilingual and matched and best is not None:
            ce = self.ensure_cross_encoder_loaded()
            if ce is not None:
                top_n = candidates_hybrid[:3]
                pairs = [(trace.normalized_query, f"{c['question']} | {c['answer']}") for c in top_n]
                logits = [float(x) for x in ce.predict(pairs, show_progress_bar=False)]
                best_ce_idx = max(range(len(logits)), key=lambda i: logits[i])
                cross_encoder_score = round(logits[best_ce_idx], 3)
                # Rerank among top 3 if another candidate has notably higher cross-encoder relevance
                if logits[best_ce_idx] > logits[0] + 0.5 and top_n[best_ce_idx]["semantic_score"] >= threshold_applied:
                    best = top_n[best_ce_idx]
                    candidates_hybrid = [best] + [c for c in candidates_hybrid if c["faq_id"] != best["faq_id"]]
                else:
                    cross_encoder_score = round(logits[0], 3)
                if cross_encoder_score < -3.2:
                    matched = False

        # Detect broad/ambiguous queries where top candidates score closely within 0.015
        ambiguous = False
        disambiguation_options: list[dict[str, Any]] = []
        if matched and best is not None and scoring_mode != "exact_question" and len(trace.filtered_tokens) <= 3 and len(candidates_hybrid) >= 2:
            second = candidates_hybrid[1]
            if (best["hybrid_score"] - second["hybrid_score"]) <= 0.015:
                ambiguous = True
                disambiguation_options = [
                    {
                        "faq_id": c["faq_id"],
                        "question": c["question"],
                        "category": c["category"],
                        "semantic_score": c["semantic_score"],
                        "hybrid_score": c["hybrid_score"],
                        "source": c["source"],
                    }
                    for c in candidates_hybrid[:4]
                    if (best["hybrid_score"] - c["hybrid_score"]) <= 0.03
                ]

        # Related questions: top alternatives excluding best match
        related_floor = max(0.68, threshold_applied - 0.08)
        related_questions = [
            {
                "faq_id": c["faq_id"],
                "question": c["question"],
                "category": c["category"],
                "semantic_score": c["semantic_score"],
                "hybrid_score": c["hybrid_score"],
                "source": c["source"],
            }
            for c in candidates_hybrid[int(matched) : top_k + 2]
            if c["hybrid_score"] >= related_floor
        ][:4]

        # Follow-up suggestions: pick complementary FAQs (same category first, then adjacent matches)
        follow_ups: list[dict[str, str]] = []
        seen_ids = {best["faq_id"]} if best else set()
        for r in related_questions:
            if r["faq_id"] not in seen_ids:
                follow_ups.append({"faq_id": r["faq_id"], "question": r["question"], "category": r["category"]})
                seen_ids.add(r["faq_id"])
        if best and len(follow_ups) < 3:
            for faq in self.faqs:
                if faq.category == best["category"] and faq.id not in seen_ids:
                    follow_ups.append({"faq_id": faq.id, "question": faq.question, "category": faq.category})
                    seen_ids.add(faq.id)
                    if len(follow_ups) >= 3:
                        break

        latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return {
            "query": query,
            "matched": matched,
            "ambiguous": ambiguous,
            "disambiguation_options": disambiguation_options,
            "cross_encoder_score": cross_encoder_score,
            "best_match": best,
            "candidates": candidates_hybrid[:top_k],
            "semantic_top": candidates_semantic[:top_k],
            "keyword_top": candidates_keyword[:top_k],
            "related_questions": related_questions,
            "follow_up_suggestions": follow_ups[:3],
            "nlp_trace": trace.to_dict(),
            "threshold_requested": round(threshold, 4),
            "threshold_applied": threshold_applied,
            "scoring_mode": scoring_mode,
            "latency_ms": latency_ms,
            "query_embedding": q_emb.tolist(),
        }

    @staticmethod
    def cluster_unanswered_questions(
        gaps: list[dict[str, Any]], similarity_threshold: float = 0.83
    ) -> list[dict[str, Any]]:
        """Group semantically similar unanswered questions via cosine connected components."""
        if not gaps:
            return []

        n = len(gaps)
        embeddings: list[Optional[np.ndarray]] = []
        for g in gaps:
            emb_raw = g.get("embedding")
            if emb_raw:
                vec = np.asarray(emb_raw, dtype=np.float32)
                norm = np.linalg.norm(vec)
                embeddings.append(vec / norm if norm > 0 else None)
            else:
                embeddings.append(None)

        parent = list(range(n))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a: int, b: int) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra

        for i in range(n):
            if embeddings[i] is None:
                continue
            for j in range(i + 1, n):
                if embeddings[j] is None:
                    continue
                sim = float(np.dot(embeddings[i], embeddings[j]))
                if sim >= similarity_threshold:
                    union(i, j)

        groups: dict[int, list[dict[str, Any]]] = defaultdict(list)
        for i, g in enumerate(gaps):
            groups[find(i)].append(g)

        clusters: list[dict[str, Any]] = []
        for root_idx, members in groups.items():
            # Representative = most recent or shortest clean question
            members_sorted = sorted(members, key=lambda m: m.get("created_at", ""), reverse=True)
            rep = members_sorted[0]
            clusters.append(
                {
                    "cluster_id": f"cluster-{root_idx}",
                    "representative_question": rep["question"],
                    "count": len(members_sorted),
                    "languages": sorted({m.get("detected_language", "en") for m in members_sorted}),
                    "avg_best_score": round(
                        sum(float(m.get("best_score", 0.0)) for m in members_sorted) / len(members_sorted), 4
                    ),
                    "items": [
                        {k: v for k, v in m.items() if k != "embedding"}
                        for m in members_sorted
                    ],
                }
            )

        clusters.sort(key=lambda c: (c["count"], c["items"][0].get("created_at", "")), reverse=True)
        return clusters
