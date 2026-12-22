"""Export the assignment dataset for the browser build without loading a model."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.data.localized import DETAILS, PASSAGES, TOPICS, scholarship
from app.data.seed_data import CATEGORIES_SEED, UNIVERSITY_FAQS

data = {
    "categories": CATEGORIES_SEED,
    "faqs": UNIVERSITY_FAQS,
    "topics": TOPICS,
    "details": DETAILS,
    "passages": dict(PASSAGES),
}
for key, question in {
    "scholarship": "renew",
    "review": "review",
    "backlog": "backlog",
    **{f"tier{tier}": f"{tier}%" for tier in (25, 50, 100)},
    **{f"backlog{tier}": "backlog" for tier in (25, 50, 100)},
}.items():
    history = [key.removeprefix("backlog") + "%"] if key.startswith("backlog") and key != "backlog" else []
    data["passages"][key] = [scholarship(question, language, history) for language in ("en", "hi", "gu")]
output = ROOT / "frontend/public/faqs.json"
output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
