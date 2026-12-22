# Quill — Intelligent Semantic Knowledge Assistance Platform

**CodeAlpha Artificial Intelligence Internship • Task 2 — Chatbot for FAQs**
**Repository Name:** `CodeAlpha_Quill`

Quill is a full-stack, local-first semantic FAQ knowledge assistance platform. Rather than relying on brittle keyword rules or external paid LLM APIs, it combines **NLTK linguistic preprocessing**, **vocabulary-guided fuzzy spelling repair**, **local multilingual dense embeddings (`intfloat/multilingual-e5-small`)**, **BM25 lexical scoring**, and **threshold-gated Knowledge Gap Detection**.

> **Demonstration Knowledge Base Notice:** The default 112-FAQ dataset represents the fictional *Aurelia University Demonstration Knowledge Base*. All policies, percentages, dates, and placeholder contact strings are demonstration sample data unless verified or replaced by an administrator.

---

## Public FAQ chatbot

The public build runs directly in the browser. It normalizes and tokenizes questions, expands common abbreviations, checks spelling against the FAQ vocabulary, and compares word vectors using TF-IDF and cosine similarity. It prioritizes exact FAQs and aliases, supports common English, Hindi and Gujarati follow-ups, and shows the original stored answer when a shorter FAQ passage is available. The bundled university data is fictional.

```bash
cd frontend
npm ci
npm test
VITE_PUBLIC_DEMO=1 npm run build -- --base "./"
npm run preview
```

GitHub Pages publishes this static build from the workflow in `.github/workflows/pages.yml`. The site uses hash-based navigation on the project URL. It needs no server, model download, API key or hosted account for visitors. After changing the bundled sample FAQs, run `python3 deploy/export_faq.py` from the project root and commit the updated dataset.

The optional local Python workspace also includes NLTK preprocessing, hybrid semantic search, chat history and FAQ management.

## Quick demonstration

Open the homepage to ask a question without creating a conversation. Press Cmd+K or Ctrl+K to focus the question box. The language menu changes the prompt and sample questions. Open a topic to filter the library, expand an answer and select **Save** to bookmark it in this browser. Select **Saved** in the library to view bookmarks within the current filters.

1. Open `/chat` and type **scholarship renew**. Select the suggested CGPA question to retrieve its saved answer. The browser searches the loaded questions, keywords and variations while you type.
2. Ask **scolarship renewl cgpa reqirement** and expand **How this answer was found** to inspect corrections, similarity and the decision threshold.
3. Ask **certificate** to explore related interpretations. Ask **How do I reset my Instagram password?** on the homepage to see a rejected question without saving it.
4. In the admin playground, run the 24 built-in evaluation cases with the university pack and the default threshold. These cases test specific examples and do not estimate accuracy on new questions.

This app is intended for local demonstration. Conversation history is shared across clients. Before offering it to multiple users, add per-user access controls, change the default administrator password and replace the example policies. Common topics have localized passages. The remaining FAQ answers use the stored language.

## Key Capabilities

1. **Core NLP & Hybrid Semantic Retrieval (`backend/app/nlp/`)**
   - **NLTK Preprocessing:** Tokenization (`punkt_tab`), POS-aware lemmatization (`WordNetLemmatizer` + `averaged_perceptron_tagger_eng`), Snowball stemming, and conversational prefix stripping.
   - **Domain Abbreviation Expansion & Fuzzy Spell Repair:** Expands student/institutional shorthand (`cgpa`, `noc`, `erp`, `attn`, `sem`, `ppo`, `btech`, `wfh`, etc.), detects foreign out-of-KB entity tokens, and repairs misspellings (e.g., `scolarship` → `scholarship`) using `RapidFuzz` constrained against NLTK WordNet and the live knowledge base vocabulary.
   - **Local Multilingual Semantic Embeddings & Cross-Encoder Gate:** Uses `intfloat/multilingual-e5-small` (384 dimensions) locally with asymmetric `query:` / `passage:` prefixes and SQLite float32 vector caching across canonical questions and alternative phrasing variations, paired with `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1` as a cross-lingual verification gate for Hindi and Gujarati queries.
   - **Hybrid Ranking, Disambiguation & Zero-Hallucination Gate:** Blends dense cosine similarity with normalized BM25 + keyword coverage (`0.88 * semantic + 0.12 * keyword - oov_penalty` for English; E5 cosine + Cross-Encoder gate for Hindi and Gujarati), surfaces disambiguation chips when short/broad queries match multiple FAQs closely, and logs below-threshold unknowns to Knowledge Gaps.
   - **Multilingual Matching:** Tested and supported for **English (`en`)**, **Hindi (`hi`)**, and **Gujarati (`gu`)**.

2. **8 Interconnected Application Pages (`frontend/src/pages/`)**
   - `/` — **Landing Page:** Original Quill branding, *"Knowledge, understood."* headline, live interactive retrieval demonstration, workflow architecture, and capabilities.
   - `/chat` — **AI Chat Workspace:** Persistent conversation history (create, rename, search, delete), category-based starter prompts, follow-up suggestions, Markdown answers, copy, regenerate, thumbs-up/down feedback with optional notes, semantic score display (explicitly distinguished from truth probability), and expandable **Answer Intelligence** panels.
   - `/explorer` — **Interactive Knowledge Explorer:** Toggleable Semantic vs Keyword search, category filters, frequently accessed topics, expandable answer cards, and live related questions.
   - `/admin/knowledge` — **Knowledge Management** *(Admin Protected)*: CRUD for FAQs and question variations, category management, CSV/JSON bulk import and export, live response preview, semantic index rebuild, replaceable domain packs (`university_demo`, `saas_support_demo`), and feedback review.
   - `/admin/analytics` — **AI Analytics Dashboard** *(Admin Protected)*: 100% real measured telemetry (zero fabricated numbers), date filters (`7d`, `30d`, `90d`, `All`), interactive SVG volume chart, popular categories, top FAQs, satisfaction rate, and honest empty states.
   - `/admin/gaps` — **Knowledge Gaps Dashboard** *(Admin Protected)*: Logs unanswered questions, groups semantically similar gaps via cosine clustering, and converts clusters into verified FAQs with automatic index updates.
   - `/admin/playground` — **AI Testing Playground** *(Admin Protected)*: Live threshold slider, side-by-side Hybrid vs Semantic-only vs BM25-only comparison, NLP trace debugger, and automated 24-case evaluation benchmark suite.
   - `/settings` — **Settings:** Light/Dark warm-editorial theme switcher plus protected AI threshold, NLP toggles, index status, and password rotation.

---

## Project Structure

```text
CodeAlpha_Quill/
├── backend/
│   ├── app/
│   │   ├── core/          # Configuration & PBKDF2 / HMAC-SHA256 auth
│   │   ├── data/          # 112-FAQ university dataset & replaceable KB packs
│   │   ├── nlp/           # NLTK preprocessor, RapidFuzz spell repair & E5+BM25 engine
│   │   ├── routers/       # FastAPI routes (chat, knowledge, admin, playground)
│   │   ├── services/      # Runtime state coordinator & QA pipeline service
│   │   ├── db.py          # SQLite schema, embedding cache, analytics & gap store
│   │   ├── schemas.py     # Pydantic v2 validation models
│   │   └── main.py        # FastAPI lifespan & optional built SPA static serving
│   ├── tests/
│   │   └── test_api_and_nlp.py
│   ├── requirements.txt
│   └── setup_nltk.py
├── frontend/
│   ├── src/
│   │   ├── components/    # QuillLogo, WorkspaceLayout, AnswerIntelligencePanel, AdminGate
│   │   ├── context/       # ThemeContext & AuthContext
│   │   ├── lib/           # Typed API client
│   │   ├── pages/         # All 8 interconnected React pages
│   │   └── types/         # TypeScript interfaces
│   ├── index.html
│   └── package.json
├── docs/
│   └── AI_METHODOLOGY_AND_ARCHITECTURE.md
├── .env.example
├── start.sh
└── README.md
```

---

## Local Setup & Running Instructions

### Prerequisites
- **Python 3.11 or 3.12** (tested with Python 3.12.14 on macOS Apple Silicon)
- **Node.js 20+** and `npm`

### 1. Backend Setup
```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python setup_nltk.py
```
> On first startup, `sentence-transformers` downloads `intfloat/multilingual-e5-small` (~470 MB, free open-weight model from Hugging Face) into your local Hugging Face cache. No paid API keys are required.

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run build
```

### 3. Configuration (Optional)
Set `ASKORA_ADMIN_PASSWORD` in your shell before the first launch of a new local database if you intend to use the admin console. The default user name is `admin`. If you omit the variable, Quill seeds the database with a randomly generated password. Existing databases keep their configured credentials. The GitHub Pages demo has no administrator login.

### 4. Run the Application

**Option A — Combined Production Mode (FastAPI serves API + built SPA on port 8000):**
```bash
./start.sh --local
```
Open `http://127.0.0.1:8000` in your browser.

**Option B — Development Mode (FastAPI on `:8000` + Vite HMR on `:5173`):**
```bash
./start.sh
```
Open `http://127.0.0.1:5173`.

---

## Running Automated Tests

```bash
# Backend NLP, Auth, Analytics, Knowledge Gaps, and Evaluation tests
HF_HUB_OFFLINE=1 backend/.venv/bin/pytest backend/tests/test_api_and_nlp.py -v

# Suggestion tests (Node 22.6+), TypeScript check and production build
cd frontend && npm test && npm run build
```

See [`docs/AI_METHODOLOGY_AND_ARCHITECTURE.md`](docs/AI_METHODOLOGY_AND_ARCHITECTURE.md) for a detailed explanation of the retrieval mathematics, calibration, evaluation methodology, and system limitations.
