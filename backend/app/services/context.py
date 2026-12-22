"""Decide whether to carry a topic forward before attempting a model rewrite."""
import re

from app.data import localized

FOLLOW = re.compile(
    r"^(?:and\b|what about|how about|what if|तो |और |अगर |उस|इस|અને |જો |એના|તેના)"
    r"|\b(?:that|those|them|it|this|ones?|also|there|instead|simplify|shorter)\b"
    r"|वाली|वाले|भी\b|એનું|વાળી|પણ\b|ફરીથી|इसके|उसके"
)
# Short, topic-dependent questions which need no pronoun.
ELLIPSIS = re.compile(
    r"^(?:how (?:long|many|much)|when|where|why|कितन|कब|कहाँ|કેટલ|ક્યારે|ક્યાં)"
)
SPECIFIC = re.compile(
    r"instagram|netflix|google|facebook|whatsapp|gmail|reset|forgot|change my|रीसेट|ભૂલી|રીસેટ"
)


def short_admission(text: str) -> bool:
    return len(text.split()) <= 8 and bool(re.search(
        r"प्रवेश|दाखिल|પ્રવેશ|એડમિશન", text
    )) and bool(re.search(r"शुरू|आरंभ|અરજી|શરૂ|अंतिम|છેલ્લી", text))


def route(text, previous, result, engine):
    """Return an unambiguous FAQ anchor, or allow a contextual rewrite when warranted."""
    if result["scoring_mode"] == "exact_question":
        return None, False
    direct = result["best_match"]["faq_id"] if result["matched"] else None
    explicit = localized.topic(text)
    if explicit == "adm-02" and not re.search(r"fee|refund|cancel|रद्द|फीस|ફી|રદ", text):
        dates = localized.detail(explicit, text)
        record = engine.faq_by_id.get(explicit)
        if (dates and direct != explicit and record and record.is_demo and short_admission(text)
                and record.answer == localized.SEED[explicit]["answer"]):
            return record, False
    cue = FOLLOW.search(text)
    # A time reference alone does not make a new, unrelated question a follow-up.
    if re.search(r"weather|forecast|recipe|मौसम|रेसिपी|હવામાન|રેસીપી", text):
        return None, False
    short = len(text.split()) <= 9
    if (previous and previous.id == "sch-02" and explicit in {None, previous.id}
            and previous.is_demo and previous.answer == localized.SEED[previous.id]["answer"]
            and localized.detail(previous.id, text) == "review" and short and (cue or explicit)):
        return previous, False
    if explicit:
        # Alternative native spellings may fail the English index's cross-language cutoff.
        record = engine.faq_by_id.get(explicit)
        if (not direct and record and record.is_demo and record.answer == localized.SEED[explicit]["answer"]
                and localized.detail(explicit, text)
                and result["nlp_trace"]["detected_language"] != "en" and not SPECIFIC.search(text)
                and any(c["faq_id"] == explicit for c in result["candidates"][:2])):
            return record, False
        return None, False
    if not previous or SPECIFIC.search(text):
        return None, False
    seed = localized.SEED.get(previous.id)
    key = localized.detail(previous.id, text) if previous.is_demo and seed and previous.answer == seed["answer"] else None
    if key and short:
        # Never carry forward a generic verb as if it were a subject.
        specific = key in {"sunday", "weekday", "graduate", "undergrad", "spring", "fall",
                           "tier", "devices", "backlog", "late", "borrow", "locked"}
        if key == "login":
            specific = bool(re.search("password|पासवर्ड|પાસવર્ડ|ssid", text))
        if specific and (not direct or direct == previous.id or cue):
            return previous, False
        if not direct and ELLIPSIS.search(text) and len(text.split()) <= 5:
            return previous, False
    if direct and direct != previous.id and len(text.split()) > 4 and not result["ambiguous"]:
        return None, False
    if direct == previous.id and key:
        return None, False
    return None, bool(cue or (not direct and ELLIPSIS.search(text) and len(text.split()) <= 4))
