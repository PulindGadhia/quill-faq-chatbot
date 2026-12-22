# Quill FAQ Chatbot

Quill helps students find answers about admissions, scholarships, examinations, and campus services. The live demo searches **112 sample FAQs across eight topics** and supports common follow-ups in **English, Hindi, and Gujarati**.

**[Try the live chatbot](https://pulindgadhia.github.io/quill-faq-chatbot/)** · [Browse the FAQ library](https://pulindgadhia.github.io/quill-faq-chatbot/#/explorer)

Built for **CodeAlpha Artificial Intelligence Internship, Task 2 — Chatbot for FAQs**. The bundled Aurelia University policies are fictional examples.

## Try a conversation

| Language | First question | Follow-up |
| --- | --- | --- |
| English | How can I renew my scholarship? | What about the 50% one? |
| Hindi | लाइब्रेरी कब खुलती है? | रविवार को भी? |
| Gujarati | પરીક્ષાની હોલ ટિકિટ કેવી રીતે ડાઉનલોડ કરવી? | કેટલા દિવસ પહેલાં મળે છે? |

Try asking about the weather in London to see how Quill handles a question outside the FAQ library. Expand **How this answer was found** to inspect the match.

## Assignment requirements

| Requirement | Implementation |
| --- | --- |
| Collect questions and answers | 112 sample university FAQs with categories, keywords, alternative phrasings, and source labels. |
| Preprocess text | Unicode normalization, tokenization, stop-word filtering, abbreviation expansion, and vocabulary-based spelling repair. The optional Python backend also uses NLTK. |
| Find the closest FAQ | Exact questions and aliases take priority. Other questions are ranked using TF-IDF and cosine similarity. |
| Display the best answer | Quill returns the stored answer or a corresponding localized passage. When the match is too weak, it asks for more detail. |
| Provide an optional chat interface | Responsive chat, suggested questions, follow-ups, a searchable FAQ library, and browser bookmarks. |

## How it works

The **public demo** runs in React and TypeScript on GitHub Pages. The browser loads the bundled FAQ data, preprocesses the question, and compares it with the indexed questions and aliases. Supported short follow-ups use the preceding topic. The demo needs no backend server, API key, or model download.

The **optional local workspace** uses FastAPI and SQLite. It adds chat history, feedback, FAQ management, and a retrieval testing playground. Its search uses NLTK, multilingual E5 embeddings, and BM25 keyword scoring.

Common topics have checked Hindi and Gujarati passages. Other answers appear in the language stored in the FAQ library.

## Run the public demo locally

Use **Node.js 22 or later**. From the repository root, run:

```bash
cd frontend
npm ci
npm test
VITE_PUBLIC_DEMO=1 npm run build -- --base ./
npm run preview
```

Open the preview URL printed by Vite. GitHub Actions runs the frontend tests, builds the same static site, and publishes it to GitHub Pages on pushes to `main`.

## Run the optional local workspace

Use **Python 3.12** and **Node.js 22 or later**. From the repository root, run:

```bash
python3.12 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
backend/.venv/bin/python backend/setup_nltk.py
npm --prefix frontend ci
./start.sh
```

Open [the local workspace](http://127.0.0.1:5173/). The backend downloads its embedding model on first startup. To use the admin console with a fresh database, set `ASKORA_ADMIN_PASSWORD` in your shell before launching. The default username is `admin`.

## Tests and project structure

The frontend suite checks canonical matching for all 112 FAQs, a paraphrased question, multilingual follow-ups, out-of-topic questions, and suggestions. After starting the local backend once to cache its embedding model, run the backend suite with `backend/.venv/bin/python -m pytest backend/tests -q`.

| Path | Purpose |
| --- | --- |
| [`frontend/src/lib/faqSearch.ts`](frontend/src/lib/faqSearch.ts) | Browser preprocessing and FAQ ranking |
| [`frontend/public/faqs.json`](frontend/public/faqs.json) | Public FAQ dataset |
| [`backend/app/`](backend/app/) | Optional local API, NLTK pipeline, and knowledge management |
| [`deploy/export_faq.py`](deploy/export_faq.py) | Re-export the browser dataset after changing the bundled FAQs |
| [`.github/workflows/pages.yml`](.github/workflows/pages.yml) | Build, test, and deploy to GitHub Pages |

For details on the local retrieval pipeline, see the [architecture and evaluation notes](docs/AI_METHODOLOGY_AND_ARCHITECTURE.md).
