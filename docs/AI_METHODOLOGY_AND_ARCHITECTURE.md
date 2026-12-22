# Quill — AI Matching Algorithm, System Architecture & Evaluation

## 1. System Architecture

Quill uses a decoupled two-tier local architecture with SQLite persistence and an in-memory vectorized index:

```text
React + TypeScript SPA (frontend/)
   │  REST JSON + Bearer HMAC Token (Admin routes)
   ▼
FastAPI Backend (backend/app/main.py)
   ├── /api/chat/*, /api/conversations/*, /api/demo/*
   ├── /api/explorer/*
   ├── /api/auth/*
   ├── /api/admin/faqs/*, /api/admin/categories/*, /api/admin/gaps/*
   ├── /api/admin/analytics, /api/admin/settings
   └── /api/admin/playground/*
          │
          ├──► NLPPreprocessor (NLTK + RapidFuzz)
          ├──► SemanticFAQEngine (intfloat/multilingual-e5-small + BM25)
          └──► SQLite (askora.db: FAQs, float32 vector cache, chats, query_logs, gaps)
```

### Embedding Cache Optimization
Encoding 530 passages (canonical questions, keyword contexts, and phrasing variations across 112 FAQs) takes ~3.2 seconds on CPU. To avoid recomputing embeddings on every restart:
- Each FAQ produces a deterministic `sha256` content hash (`faq_content_hash`) over its model ID, category, question, keywords, and variations.
- Embeddings (`float32`, shape `N_passages × 384`) are stored as binary `BLOB`s in `faq_embeddings`.
- On startup or incremental FAQ edits, unchanged FAQs load directly from SQLite cache (`cache_hits = 112`), stacking into a normalized `np.ndarray` matrix for single-matrix dot-product similarity.

---

## 2. AI Matching Algorithm

### Stage 1: Linguistic Preprocessing (`NLPPreprocessor`)
1. **Unicode Normalization & Language Detection:** NFKC normalization followed by Unicode script counting for Devanagari (`\u0900–\u097F` → `hi`), Gujarati (`\u0A80–\u0AFF` → `gu`), and Latin (`en`).
2. **Conversational Lead-in Stripping:** Regex cleanup removes greetings (`"Hey Askora"`, `"Can you please tell me..."`) so filler phrases do not dilute embeddings.
3. **NLTK Tokenization & Vocabulary-Guided Spell Repair:** Uses `nltk.word_tokenize`. Any alphabetic English word (`len >= 4`) absent from the domain KB vocabulary, stopwords, and NLTK WordNet (`wordnet.synsets`) is checked via `rapidfuzz.process.extractOne` (`fuzz.ratio`, cutoff 78–80%, edit length delta ≤ 2). This repairs typos (`scolarship` → `scholarship`, `renewl` → `renewal`) without corrupting valid common English words.
4. **Abbreviation Expansion:** Domain dictionary maps shorthand tokens (`cgpa`, `noc`, `erp`, `attn`, `sem`, `ppo`, `btech`, `wfh`, etc.) to expanded phrases for retrieval while preserving original tokens.
5. **POS-Aware Lemmatization & Stemming:** Applies `nltk.pos_tag` mapped to WordNet POS tags (`WordNetLemmatizer`) plus `SnowballStemmer` for lexical indexing.

### Stage 2: Dense Semantic Similarity (`intfloat/multilingual-e5-small`)
E5 models are trained with asymmetric prefixes:
- Indexed FAQ passages use `"passage: ..."` (covering category + question + keywords, canonical question, and each alternative phrasing variation).
- Queries use `"query: ..."` (using expanded/repaired English text, or original normalized Devanagari/Gujarati text).
- Vectors are L2-normalized (`normalize_embeddings=True`), so cosine similarity equals exact dot product. Each FAQ's semantic score is the maximum cosine similarity across its canonical and variation passages.

### Stage 3: Weighted BM25 Lexical Scoring & Hybrid Fusion
To handle exact acronyms, IDs, and OOV negative guards:
- **BM25 (`k1 = 1.4, b = 0.65`)** weights high-signal fields (`category`, `question`, `variations`, `keywords` at `2.5×`, explicit keyword tags `+3.0`) higher than answer body text (`1.0×`).
- **OOV Penalty for Unknown Entities:** Query tokens absent from the entire knowledge base receive maximum theoretical IDF (`log(1 + (N + 0.5) / 0.5)`), ensuring out-of-domain queries containing foreign proper nouns (e.g., `"Netflix"`) do not score high lexically simply by matching `"password"` or `"reset"`.
- **Scoring Fusion:**
  - **English (`en`):** `hybrid_score = 0.88 * semantic_score + 0.12 * keyword_score - oov_penalty` (where `oov_penalty = 0.06` when foreign out-of-KB entities absent from both KB vocabulary and WordNet are present), checked against `threshold` (default `0.80`).
  - **Hindi / Gujarati (`hi` / `gu`):** Since the knowledge base is authored in English, English BM25 overlap is bypassed (`scoring_mode = "cross_lingual_semantic_ce"`), `semantic_score` is evaluated against `min(0.95, threshold + 0.03)` (`0.83` at default `0.80`), and top candidates are verified by the local `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1` reranker (`logit >= -3.2`) against full question + answer text to block cross-lingual false positives.

A saved question that matches after Unicode normalization, case folding, whitespace cleanup and trimming final sentence punctuation receives a ranking score of 1.0. The separate cosine and BM25 values stay visible. This rule prioritizes a question selected from the suggestions and does not verify the answer. The multilingual setting still applies.

### Stage 4: Ambiguity Detection, Score Honesty & Knowledge Gap Clustering
- Broad/short queries (`<= 3` content tokens) whose top candidates score within `0.015` trigger `ambiguous = True`, surfacing clickable disambiguation options in the Chat UI alongside the top match.
- UI panels explicitly distinguish **cosine similarity** from a **probability of factual correctness**.
- Unmatched chat questions are recorded in `unanswered_questions` along with their 384-dim embedding vector and are grouped into clusters via cosine similarity (`>= 0.83`) connected components.

---

## 3. Evaluation Process & Observed Results

The `AI Testing Playground` ships with a 24-case evaluation benchmark (`DEFAULT_EVAL_CASES` in `backend/app/db.py`) spanning:
- Clean & hard paraphrases (Admissions, Academics, Examinations, Scholarships, Placements, Facilities, Student Services)
- Abbreviations & spelling typos (`hw much attn req for sem exams`, `scolarship renewl cgpa reqirement`, `forgot erp passwrd how to login`)
- Conversational queries (`Hey Quill, I fell sick during exams...`)
- Hindi (`hi`) and Gujarati (`gu`) cross-lingual queries
- Out-of-domain & adversarial negatives in English, Hindi, and Gujarati (`chocolate chip cookies`, `California driver license`, `Netflix account password`, `Instagram password`, Hindi pizza recipe, Gujarati weather forecast)

Observed run on the full 112-FAQ index at default threshold `0.80` via `/api/admin/playground/evaluate`:
- **Benchmark Accuracy:** `24 / 24 (100.0%)`
- **Average Query Latency:** measured live per run (~10–25 ms per query on CPU)

---

## 4. Limitations & Future Scope

1. **Multilingual Response Language:** Hindi and Gujarati queries are semantically understood and matched accurately, and framed with localized Hindi/Gujarati status headers, while the retrieved policy text itself remains in the canonical language stored in the FAQ record (English by default) to avoid unverified machine-translation distortion of official rules.
2. **Romanized Transliterations (Hinglish / Gujlish):** E5 handles Devanagari (`हिन्दी`) and Gujarati (`ગુજરાતી`) scripts well; heavily Romanized slang (e.g., `"clg wifi pwd kya h"`) is less consistent than native script or English.
3. **Follow-ups** — Quill carries the prior FAQ forward for supported short questions. The published site applies TF-IDF cosine similarity and multilingual topic rules in the browser. The local Python backend additionally offers NLTK and semantic embeddings.
4. **Demonstration Data:** All 112 seeded university records are synthetic demonstration policies (`is_demo: true`) intended to be replaced or verified via Knowledge Management CSV/JSON import before institutional deployment.
