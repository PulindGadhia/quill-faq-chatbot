"""Download required NLTK corpora into backend/nltk_data for local ASKORA AI execution."""

from pathlib import Path
import nltk

TARGET_DIR = Path(__file__).resolve().parent / "nltk_data"
TARGET_DIR.mkdir(parents=True, exist_ok=True)

CORPORA = [
    "punkt",
    "punkt_tab",
    "wordnet",
    "omw-1.4",
    "stopwords",
    "averaged_perceptron_tagger_eng",
]

if __name__ == "__main__":
    for corpus in CORPORA:
        print(f"Downloading NLTK corpus: {corpus}")
        nltk.download(corpus, download_dir=str(TARGET_DIR), quiet=False)
    print(f"NLTK setup complete at {TARGET_DIR}")
