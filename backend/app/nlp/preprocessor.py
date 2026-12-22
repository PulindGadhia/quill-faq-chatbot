"""Real NLP preprocessing pipeline using NLTK and RapidFuzz for Quill."""

from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import asdict, dataclass, field
from pathlib import Path

import nltk
from nltk.corpus import stopwords, wordnet
from nltk.stem import SnowballStemmer, WordNetLemmatizer
from rapidfuzz import fuzz, process

# Configure local nltk_data directory inside backend/ if present
_BACKEND_DIR = Path(__file__).resolve().parents[2]
_LOCAL_NLTK_DATA = _BACKEND_DIR / "nltk_data"
if _LOCAL_NLTK_DATA.exists() and str(_LOCAL_NLTK_DATA) not in nltk.data.path:
    nltk.data.path.insert(0, str(_LOCAL_NLTK_DATA))


ABBREVIATIONS: dict[str, str] = {
    "ug": "undergraduate",
    "pg": "postgraduate",
    "cgpa": "cumulative grade point average",
    "sgpa": "semester grade point average",
    "gpa": "grade point average",
    "noc": "no objection certificate",
    "erp": "enterprise resource planning student portal",
    "lor": "letter of recommendation",
    "sop": "statement of purpose",
    "tc": "transfer certificate",
    "pdc": "provisional degree certificate",
    "ufm": "unfair means",
    "ppo": "pre placement offer",
    "ppi": "pre placement interview",
    "ta": "teaching assistantship",
    "ra": "research assistantship",
    "bgv": "background verification",
    "ctc": "cost to company salary",
    "lib": "library",
    "sem": "semester",
    "exam": "examination",
    "exams": "examinations",
    "attn": "attendance",
    "schol": "scholarship",
    "dept": "department",
    "btech": "bachelor of technology",
    "mtech": "master of technology",
    "mba": "master of business administration",
    "bsc": "bachelor of science",
    "msc": "master of science",
    "phd": "doctorate research",
    "wifi": "wi-fi wireless internet",
    "wfh": "work from home remote",
    "kt": "backlog supplementary failed",
    "hod": "head of department",
    "frro": "foreigners regional registration office visa",
    "mooc": "online course",
    "nptel": "online course nptel",
    "id": "identification",
    "lms": "learning management system",
    "cdpc": "career development placement cell",
    "asat": "admissions scholastic aptitude test",
    "midsem": "mid semester examination",
    "endsem": "end semester examination",
    "reval": "re-evaluation",
    "recheck": "re-evaluation",
    "rechecking": "re-evaluation",
    "dorm": "hostel accommodation",
    "dorms": "hostel accommodation",
    "canteen": "dining mess cafeteria",
    "xerox": "photocopy print",
    "clg": "university college",
    "uni": "university",
    "prof": "professor faculty",
    "profs": "professor faculty",
    "subs": "subjects courses",
    "sub": "subject course",
    "doc": "document",
    "docs": "documents",
    "info": "information",
    "reg": "registration",
    "req": "required requirement",
    "min": "minimum",
    "max": "maximum",
    "amt": "amount",
    "yr": "year",
    "yrs": "years",
    "plz": "please",
    "pls": "please",
    "u": "you",
    "ur": "your",
    "hw": "how",
    "wat": "what",
    "wen": "when",
    "whr": "where",
    "abt": "about",
    "bcz": "because",
    "coz": "because",
}

CONVERSATIONAL_PREFIXES = [
    r"^(?:hi|hello|hey|namaste|good\s+(?:morning|afternoon|evening))\s*(?:(?:quill|askora)(?:\s+ai)?)?[,\s!.:-]*",
    r"^(?:can\s+you\s+(?:please\s+)?(?:tell|explain|help)\s+me(?:\s+about|\s+with)?|could\s+you\s+tell\s+me|please\s+(?:tell|explain)|i\s+(?:want|would\s+like)\s+to\s+know(?:\s+about)?|i\s+have\s+a\s+question\s+(?:about|regarding)|tell\s+me(?:\s+about)?|what\s+do\s+you\s+know\s+about)\s+",
]

COMMON_STOPWORDS_KEEP = {
    "no",
    "not",
    "nor",
    "off",
    "out",
    "before",
    "after",
    "above",
    "below",
    "during",
    "under",
    "more",
    "most",
    "other",
    "only",
    "same",
    "own",
    "when",
    "where",
    "how",
    "why",
    "what",
    "which",
    "who",
    "whom",
    "against",
    "between",
    "through",
    "with",
    "without",
}

SAFE_ENGLISH_WORDS = {
    "hello", "hi", "hey", "please", "thanks", "thank", "tell", "know", "want",
    "need", "help", "what", "when", "where", "which", "who", "how", "why",
    "can", "could", "would", "should", "will", "does", "did", "done", "get",
    "got", "getting", "give", "take", "took", "taken", "make", "made", "apply",
    "applying", "applied", "check", "find", "show", "explain", "mean", "means",
    "allowed", "allow", "available", "possible", "mandatory", "compulsory",
    "required", "require", "minimum", "maximum", "much", "many", "long", "far",
    "fast", "quick", "quickly", "soon", "late", "early", "first", "second",
    "third", "final", "last", "next", "year", "years", "month", "months",
    "week", "weeks", "day", "days", "hour", "hours", "time", "times", "date",
    "dates", "percent", "percentage", "marks", "score", "scores", "grade",
    "grades", "student", "students", "college", "university", "campus",
    "course", "courses", "subject", "subjects", "class", "classes", "fee",
    "fees", "money", "cost", "pay", "paid", "paying", "payment", "free",
    "online", "offline", "digital", "form", "forms", "portal", "email",
    "password", "reset", "login", "account", "card", "cards", "lost", "missing",
    "broken", "damaged", "new", "old", "sick", "ill", "hospital", "doctor",
    "medical", "emergency", "family", "parents", "brother", "sister", "friend",
    "friends", "room", "rooms", "food", "eat", "water", "book", "books",
    "paper", "papers", "report", "letter", "certificate", "rule", "rules",
    "policy", "policies", "process", "procedure", "step", "steps", "work",
    "working", "job", "jobs", "offer", "offers", "company", "companies",
    "abroad", "foreign", "international", "india", "indian", "home", "leave",
    "break", "vacation", "holiday", "holidays", "summer", "winter", "spring",
    "fall", "semester", "semesters", "tuition", "bank", "loan", "loans",
    "stipend", "salary", "train", "bus", "metro", "bike", "car", "park",
    "parking", "laptop", "phone", "phones", "smartwatch", "wear", "clothes",
    "suit", "dress", "gym", "pool", "swim", "swimming", "club", "clubs",
    "fest", "hackathon", "conference", "research", "project", "thesis",
    "coding", "software", "library", "hostel", "mess", "exam", "exams",
    "examination", "examinations", "admission", "admissions", "scholarship",
    "scholarships", "internship", "internships", "placement", "placements",
    "attendance", "academic", "academics", "transcript", "transcripts",
    "syllabus", "syllabi", "backlog", "backlogs", "supplementary", "ragging",
    "harassment", "counseling", "counsellor", "counselor", "therapist",
    "therapy", "mental", "health", "stress", "anxiety", "refund", "withdraw",
    "withdrawal", "cancel", "cancellation", "defer", "deferral", "postpone",
    "transfer", "credits", "credit", "minor", "honors", "branch", "change",
    "switch", "audit", "probation", "calculator", "calculators", "convocation",
    "graduation", "graduating", "graduate", "graduates", "duplicate",
    "accommodations", "disability", "disabled", "extra", "scribe",
    "re-evaluation", "reevaluation", "recheck", "rechecking", "unfair",
    "cheating", "plagiarism", "bonafide", "enrollment", "enrolment",
    "installment", "installments", "emi", "sibling", "alumni", "sports",
    "cultural", "music", "robotics", "startup", "unpaid", "remote", "virtual",
    "resume", "cv", "template", "mock", "interview", "interviews", "dream",
    "super", "cutoff", "cutoffs", "opt", "verification", "background",
    "shuttle", "print", "printing", "photocopy", "bind", "binding",
    "stationery", "wheelchair", "accessible", "accessibility", "elevators",
    "ramps", "makerspace", "fablab", "3d", "printer", "atm", "parcel",
    "courier", "lockers", "security", "safety", "escort", "wifi", "wi-fi",
    "eduroam", "internet", "gpu", "compute", "cluster", "lab", "labs",
    "visiting", "visitor", "visitors", "curfew", "night", "jain", "vegan",
    "halal", "vegetarian", "diet", "dining", "fresher", "freshers",
    "undergraduate", "postgraduate", "masters", "bachelor", "bachelors",
    "diploma", "engineering", "science", "computer", "data", "ai",
    "artificial", "intelligence", "faq", "faqs", "askora", "quill", "aurelia",
}


@dataclass
class NLPTrace:
    original_query: str
    normalized_query: str
    core_query: str
    corrected_query: str
    expanded_query: str
    detected_language: str
    language_name: str
    tokens: list[str] = field(default_factory=list)
    filtered_tokens: list[str] = field(default_factory=list)
    lemmas: list[str] = field(default_factory=list)
    stems: list[str] = field(default_factory=list)
    typo_corrections: list[dict] = field(default_factory=list)
    expanded_abbreviations: list[dict] = field(default_factory=list)
    foreign_oov_tokens: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def detect_language(text: str) -> tuple[str, str]:
    """Detect primary script/language (en, hi, gu) with high reliability."""
    devanagari = 0
    gujarati = 0
    latin = 0
    for ch in text:
        code = ord(ch)
        if 0x0900 <= code <= 0x097F:
            devanagari += 1
        elif 0x0A80 <= code <= 0x0AFF:
            gujarati += 1
        elif ("a" <= ch.lower() <= "z"):
            latin += 1

    if gujarati >= 2 and gujarati >= devanagari and gujarati >= latin * 0.25:
        return "gu", "Gujarati"
    if devanagari >= 2 and devanagari >= gujarati and devanagari >= latin * 0.25:
        return "hi", "Hindi"
    return "en", "English"


def _to_wordnet_pos(treebank_tag: str) -> str:
    if treebank_tag.startswith("J"):
        return wordnet.ADJ
    if treebank_tag.startswith("V"):
        return wordnet.VERB
    if treebank_tag.startswith("R"):
        return wordnet.ADV
    return wordnet.NOUN


class NLPPreprocessor:
    """NLTK + RapidFuzz NLP preprocessor with vocabulary-guided spell repair."""

    def __init__(self) -> None:
        self.lemmatizer = WordNetLemmatizer()
        self.stemmer = SnowballStemmer("english")
        try:
            base_sw = set(stopwords.words("english"))
        except LookupError:
            base_sw = {
                "a", "an", "the", "is", "are", "was", "were", "be", "been",
                "being", "have", "has", "had", "do", "does", "did", "of", "in",
                "to", "for", "on", "at", "by", "from", "as", "it", "this",
                "that", "i", "my", "me", "we", "our", "you", "your", "he",
                "she", "they", "their", "and", "or", "but", "if", "so",
            }
        self.stopwords = base_sw - COMMON_STOPWORDS_KEEP
        self.domain_vocab: set[str] = set(SAFE_ENGLISH_WORDS) | set(ABBREVIATIONS.keys())
        self.vocab_list: list[str] = sorted(self.domain_vocab)

    def update_domain_vocabulary(self, texts: list[str]) -> None:
        """Build domain spelling dictionary dynamically from current KB texts."""
        vocab = set(SAFE_ENGLISH_WORDS) | set(ABBREVIATIONS.keys())
        for text in texts:
            for tok in re.findall(r"[a-zA-Z]{3,}", text.lower()):
                vocab.add(tok)
        self.domain_vocab = vocab
        self.vocab_list = sorted(vocab)

    def _is_valid_english_word(self, token: str) -> bool:
        if token in self.domain_vocab:
            return True
        if token in self.stopwords:
            return True
        if len(token) <= 3:
            return True
        try:
            if wordnet.synsets(token):
                return True
        except LookupError:
            pass
        return False

    def _repair_spelling(self, tokens: list[str]) -> tuple[list[str], list[dict]]:
        repaired: list[str] = []
        corrections: list[dict] = []
        for tok in tokens:
            if not tok.isalpha() or len(tok) < 4 or self._is_valid_english_word(tok):
                repaired.append(tok)
                continue

            # Search domain vocabulary for close spelling error
            match = process.extractOne(
                tok,
                self.vocab_list,
                scorer=fuzz.ratio,
                score_cutoff=78.0 if len(tok) >= 6 else 80.0,
            )
            if match:
                candidate, score, _ = match
                # Guard against wildly changing length or first letter mismatch on short words
                if abs(len(candidate) - len(tok)) <= 2 and (len(tok) >= 6 or candidate[0] == tok[0]):
                    repaired.append(candidate)
                    corrections.append(
                        {"from": tok, "to": candidate, "similarity": round(float(score) / 100.0, 3)}
                    )
                    continue
            repaired.append(tok)
        return repaired, corrections

    def _tokenize(self, text: str) -> list[str]:
        try:
            raw_tokens = nltk.word_tokenize(text)
        except LookupError:
            raw_tokens = re.findall(r"[\w%+-]+", text, flags=re.UNICODE)
        cleaned: list[str] = []
        for tok in raw_tokens:
            tok = tok.strip(".,!?;:\"'`()[]{}“”’‘")
            if tok:
                cleaned.append(tok)
        return cleaned

    def _lemmatize_with_pos(self, tokens: list[str]) -> list[str]:
        alpha_tokens = [t for t in tokens if t.isalpha()]
        pos_map: dict[str, str] = {}
        if alpha_tokens:
            try:
                tagged = nltk.pos_tag(alpha_tokens)
                pos_map = {word: _to_wordnet_pos(tag) for word, tag in tagged}
            except LookupError:
                pos_map = {}

        lemmas: list[str] = []
        for tok in tokens:
            if tok.isalpha():
                try:
                    pos = pos_map.get(tok, wordnet.NOUN)
                    lemma = self.lemmatizer.lemmatize(tok, pos=pos)
                except LookupError:
                    lemma = tok
                lemmas.append(lemma)
            else:
                lemmas.append(tok)
        return lemmas

    def preprocess(
        self,
        text: str,
        apply_spellcheck: bool = True,
        apply_abbreviations: bool = True,
    ) -> NLPTrace:
        """Run full NLP pipeline on query or passage text."""
        original = text or ""
        normalized = unicodedata.normalize("NFKC", original).strip()
        normalized = re.sub(r"\s+", " ", normalized)

        lang_code, lang_name = detect_language(normalized)

        # Strip conversational greetings/lead-ins for English/Latin queries
        core = normalized
        if lang_code == "en":
            lowered = normalized.lower()
            for pattern in CONVERSATIONAL_PREFIXES:
                lowered = re.sub(pattern, "", lowered, flags=re.IGNORECASE).strip()
            core = lowered if lowered else normalized.lower()

        if lang_code != "en":
            # Keep Devanagari/Gujarati intact while extracting alphanumeric terms too
            tokens = [
                t.lower()
                for t in re.findall(r"[\w\u0900-\u097F\u0A80-\u0AFF]+", core, flags=re.UNICODE)
                if len(t.strip()) > 0
            ]
            return NLPTrace(
                original_query=original,
                normalized_query=normalized,
                core_query=core,
                corrected_query=core,
                expanded_query=core,
                detected_language=lang_code,
                language_name=lang_name,
                tokens=tokens,
                filtered_tokens=tokens,
                lemmas=tokens,
                stems=tokens,
            )

        raw_tokens = [t.lower() for t in self._tokenize(core)]
        # Split hyphenated compounds lightly when helpful while retaining meaningful codes
        tokens: list[str] = []
        for t in raw_tokens:
            if "-" in t and not re.match(r"^[a-z]{2,4}-\d+$", t) and t != "wi-fi" and t != "10+2":
                parts = [p for p in t.split("-") if p]
                tokens.extend(parts)
            else:
                tokens.append(t)

        if apply_spellcheck:
            corrected_tokens, typo_corrections = self._repair_spelling(tokens)
        else:
            corrected_tokens, typo_corrections = list(tokens), []

        corrected_query = " ".join(corrected_tokens)

        # Expand abbreviations cleanly (preserving original token + expanded terms for retrieval)
        expanded_terms: list[str] = []
        expanded_abbreviations: list[dict] = []
        for tok in corrected_tokens:
            expanded_terms.append(tok)
            if apply_abbreviations and tok in ABBREVIATIONS:
                exp = ABBREVIATIONS[tok]
                expanded_terms.extend(exp.split())
                expanded_abbreviations.append({"abbr": tok, "expanded": exp})

        expanded_query = " ".join(expanded_terms)

        filtered = [t for t in corrected_tokens if t not in self.stopwords and (len(t) > 1 or t.isdigit())]
        if not filtered:
            filtered = list(corrected_tokens)

        lemmas = self._lemmatize_with_pos(filtered)
        stems = [self.stemmer.stem(t) if t.isalpha() else t for t in filtered]

        # Identify unknown proper-noun / foreign-entity tokens absent from both KB and WordNet
        foreign_oov: list[str] = []
        for tok in filtered:
            if not tok.isalpha() or len(tok) < 4:
                continue
            if tok in self.domain_vocab or tok in self.stopwords:
                continue
            try:
                if wordnet.synsets(tok):
                    continue
            except LookupError:
                pass
            foreign_oov.append(tok)

        return NLPTrace(
            original_query=original,
            normalized_query=normalized,
            core_query=core,
            corrected_query=corrected_query,
            expanded_query=expanded_query,
            detected_language=lang_code,
            language_name=lang_name,
            tokens=tokens,
            filtered_tokens=filtered,
            lemmas=lemmas,
            stems=stems,
            typo_corrections=typo_corrections,
            expanded_abbreviations=expanded_abbreviations,
            foreign_oov_tokens=foreign_oov,
        )

    def document_lexical_tokens(self, text: str) -> set[str]:
        """Extract normalized lemmas + stems + expansions for fast lexical matching."""
        trace = self.preprocess(text, apply_spellcheck=False)
        bag: set[str] = set(trace.filtered_tokens) | set(trace.lemmas) | set(trace.stems)
        for item in trace.expanded_abbreviations:
            for w in item["expanded"].split():
                if w not in self.stopwords:
                    bag.add(w)
                    bag.add(self.stemmer.stem(w))
        return bag
