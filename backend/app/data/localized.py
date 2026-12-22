"""Concise multilingual passages for frequently requested university policies.

Each passage is scoped to an unchanged demo FAQ. The original English FAQ stays
available for comparison. Edits and custom packs use the general retrieval path.
"""
from __future__ import annotations

import re
import unicodedata

from app.data.seed_data import UNIVERSITY_FAQS

SEED = {record["id"]: record for record in UNIVERSITY_FAQS}
LANG = {"en": 0, "hi": 1, "gu": 2}

# A short follow-up can name a detail in the previous answer without naming its topic.
DETAILS = {
    "fac-01": {
        "sunday": r"sunday|रविवार|इतवार|રવિવાર",
        "weekday": r"weekday|monday|saturday|सोमवार|शनिवार|સોમવાર|શનિવાર",
        "exams": r"exam|परीक्षा|પરીક્ષા|24/7",
        "graduate": r"\b(?:ph\.?d|pg|postgraduate)|पीएचडी|पीजी|પીએચડી|પીજી",
        "undergrad": r"undergrad|\bug\b|स्नातक|यूजी|અંડરગ્રેજ્યુએટ|યુજી|સ્નાતક",
        "borrow": r"book|borrow|किताब|पुस्तक|પુસ્તક|બુક",
        "hours": r"\bopen|\bclos|hours|timing|खुल|बंद|समय|વાગ્ય|ખૂલ|ખુલ|બંધ|સમય",
    },
    "fac-02": {
        "devices": r"device|laptops|डिवाइस|उपकरण|ડિવાઇસ|ડિવાઈસ|ઉપકરણ",
        "login": r"password|પાસવર્ડ|पासवर्ड|लॉगिन|લૉગિન|login|ssid|connect|कनेक्ट|जोड़|જોડ|કનેક્ટ",
    },
    "adm-02": {
        "late": r"\bmiss(?:ed|ing)?\b|\blate\b|देर|चूक|મોડ|ચૂકી",
        "spring": r"spring|स्प्रिंग|वसंत|સ્પ્રિંગ|વસંત",
        "fall": r"fall|autumn|फॉल|શરદ|ફોલ|ફૉલ",
        "dates": r"deadline|dates|when|कब|तारीख|किस दिन|તારીખ|ક્યારે",
    },
    "sch-02": {
        "review": r"\b(?:review|reviews|reviewed|evaluation)\b|समीक्षा|मूल्यांकन|સમીક્ષા|મૂલ્યાંકન",
        "backlog": r"backlog|बैकलॉग|બેકલોગ|બૅકલૉગ",
        "tier": r"(?<!\d)(100|50|25)\s*(?:%|percent|प्रतिशत|ફીસદી|ટકા)",
        "renew": r"renew|cgpa|सीजीपीए|नवीनीकरण|जारी|रिन्यू|સીજીપીએ|રિન્યુ|રિન્યૂ|નવીકરણ",
    },
    "exm-01": {
        "when": r"how many days|when|कितने दिन|कब|કેટલા દિવસ|ક્યારે",
        "download": r"download|डाउनलोड|ડાઉનલોડ",
    },
    "stu-02": {
        "locked": r"locked|changed.*(?:number|phone)|फोन|फ़ोन|मोबाइल|लॉक|ફોન|મોબાઇલ|લૉક",
        "reset": r"forgot|reset|भूल|रीसेट|ભૂલી|રીસેટ",
    },
    "aca-01": {"minimum": r"minimum|required|कितनी|न्यूनतम|કેટલી|ઓછામાં"},
    "int-02": {"approval": r"how long|how many days|कितने दिन|कितना समय|કેટલા દિવસ|કેટલો સમય"},
    "plc-01": {"registration": r"when|कब|ક્યારે"},
}

TOPICS = {
    "fac-01": r"library|लाइब्रेरी|पुस्तकालय|લાઇબ્રેરી|લાઈબ્રેરી|પુસ્તકાલય|ગ્રંથાલય",
    "fac-02": r"wi[ -]?fi|eduroam|वाई[ -]?फाई|वाइफाइ|વાઈ[ -]?ફાઈ|વાઇ[ -]?ફાઇ",
    "stu-02": r"\berp\b|ईआरपी|ઈઆરપી",
    "adm-02": r"admission|intake|प्रवेश(?! पत्र)|दाखिल|પ્રવેશ|એડમિશન",
    "sch-02": r"scholarship|छात्रवृत्ति|स्कॉलरशिप|શિષ્યવૃત્તિ|સ્કોલરશિપ",
    "exm-01": r"hall ticket|admit card|हॉल टिकट|एडमिट कार्ड|प्रवेश पत्र|હોલ ટિકિટ|એડમિટ કાર્ડ",
    "aca-01": r"attendance|उपस्थिति|हाजिरी|હાજરી|અટેન્ડન્સ",
    "int-02": r"\bnoc\b|एनओसी|એનઓસી",
    "plc-01": r"placement|प्लेसमेंट|પ્લેસમેન્ટ",
}


def normalize(text: str) -> str:
    return "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in text.casefold())


def topic(text: str) -> str | None:
    return next((k for k, pattern in TOPICS.items() if re.search(pattern, text)), None)


def detail(fid: str, text: str) -> str | None:
    return next((k for k, pattern in DETAILS.get(fid, {}).items() if re.search(pattern, text)), None)


PASSAGES = {
    "locked": (
        "If your account is locked or your phone number changed, take your physical ID card to the IT Service Desk in Academic Block A-102, or email `ithelp@aurelia.edu.example`. Recovery requires identity verification and takes up to 2 hours.",
        "अगर आपका नंबर बदल गया है या खाता लॉक हो गया है, तो अपना मूल पहचान पत्र लेकर एकेडमिक ब्लॉक **A-102** में आईटी हेल्प डेस्क पर जाएँ। आप `ithelp@aurelia.edu.example` पर ईमेल भी कर सकते हैं। पहचान की पुष्टि के बाद खाता बहाल होने में 2 घंटे तक लग सकते हैं।",
        "જો તમારો નંબર બદલાઈ ગયો હોય અથવા ખાતું લૉક થઈ ગયું હોય તો તમારું અસલ ઓળખપત્ર લઈને એકેડેમિક બ્લૉક **A-102**ના આઇટી હેલ્પ ડેસ્ક પર જાઓ. તમે `ithelp@aurelia.edu.example` પર ઈમેલ પણ કરી શકો છો. ઓળખની ચકાસણી પછી ખાતું ફરી ચાલુ થવામાં 2 કલાક સુધી લાગી શકે છે.",
    ),
    "reset": (
        "Select **Forgot Password** on the SSO login page. Your recovery OTP will arrive on your registered personal email or mobile number.",
        "SSO लॉगिन पेज पर **Forgot Password** चुनें। आपके रजिस्टर्ड निजी ईमेल या मोबाइल नंबर पर पासवर्ड रीसेट करने के लिए OTP आएगा।",
        "SSO લૉગિન પેજ પર **Forgot Password** પસંદ કરો. પાસવર્ડ બદલવા માટે તમારા નોંધાયેલા વ્યક્તિગત ઈમેલ અથવા મોબાઇલ નંબર પર OTP આવશે.",
    ),
    "sunday": (
        "On Sundays, the library is open from **10:00 AM to 8:00 PM**.",
        "रविवार को लाइब्रेरी **सुबह 10 बजे से रात 8 बजे तक** खुली रहती है।",
        "રવિવારે લાઇબ્રેરી **સવારે 10 વાગ્યાથી રાત્રે 8 વાગ્યા સુધી** ખુલ્લી રહે છે.",
    ),
    "weekday": (
        "Monday through Saturday, the library is open from **8:00 AM to 11:00 PM**.",
        "सोमवार से शनिवार तक लाइब्रेरी **सुबह 8 बजे से रात 11 बजे तक** खुली रहती है।",
        "સોમવારથી શનિવાર સુધી લાઇબ્રેરી **સવારે 8 વાગ્યાથી રાત્રે 11 વાગ્યા સુધી** ખુલ્લી રહે છે.",
    ),
    "exams": (
        "During midterm and end-of-semester exam periods, only the quiet reading wings stay open **24/7**.",
        "मिड-सेम और एंड-सेम परीक्षाओं के दौरान लाइब्रेरी के शांत अध्ययन कक्ष **24 घंटे** खुले रहते हैं।",
        "મિડ-સેમ અને એન્ડ-સેમ પરીક્ષાઓ દરમિયાન લાઇબ્રેરીના શાંત વાંચનખંડો **24 કલાક** ખુલ્લા રહે છે.",
    ),
    "graduate": (
        "Postgraduate and PhD students can borrow up to **10 books for 30 days**.",
        "पीजी और पीएचडी के विद्यार्थी **30 दिनों के लिए 10 किताबें** तक ले सकते हैं।",
        "પીજી અને પીએચડીના વિદ્યાર્થીઓ **30 દિવસ માટે વધુમાં વધુ 10 પુસ્તકો** લઈ શકે છે.",
    ),
    "undergrad": (
        "As an undergraduate, you can borrow up to **5 books for 14 days**.",
        "स्नातक के विद्यार्थी **14 दिनों के लिए 5 किताबें** तक ले सकते हैं।",
        "સ્નાતકના વિદ્યાર્થીઓ **14 દિવસ માટે વધુમાં વધુ 5 પુસ્તકો** લઈ શકે છે.",
    ),
    "devices": (
        "You can connect up to **4 devices at once**. IoT devices need MAC whitelisting.",
        "आप एक साथ **4 डिवाइस** तक कनेक्ट कर सकते हैं। IoT डिवाइस के लिए पहले उसका MAC पता मंज़ूर करवाना होगा।",
        "તમે એકસાથે વધુમાં વધુ **4 ડિવાઇસ** જોડી શકો છો. IoT ડિવાઇસ માટે તેનું MAC સરનામું પહેલાં મંજૂર કરાવવું પડશે.",
    ),
    "login": (
        "Select **Aurelia-Campus** or **eduroam** and sign in with your university email and **ERP password**.",
        "**Aurelia-Campus** या **eduroam** चुनें। फिर यूनिवर्सिटी के ईमेल और अपने **ERP पासवर्ड** से लॉग इन करें।",
        "**Aurelia-Campus** અથવા **eduroam** પસંદ કરો. પછી યુનિવર્સિટીના ઈમેલ અને તમારા **ERP પાસવર્ડ**થી લૉગ ઇન કરો.",
    ),
    "fall": (
        "For the August intake, regular applications run from **January 15 to May 31**. Early decision closes **March 15**.",
        "अगस्त में शुरू होने वाले सत्र के लिए **15 जनवरी से 31 मई** तक आवेदन कर सकते हैं। अर्ली डिसीज़न की अंतिम तारीख **15 मार्च** है।",
        "ઓગસ્ટમાં શરૂ થતા સત્ર માટે **15 જાન્યુઆરીથી 31 મે** સુધી અરજી કરી શકો છો. અર્લી ડિસિઝન માટે છેલ્લી તારીખ **15 માર્ચ** છે.",
    ),
    "spring": (
        "For the January intake, applications run from **September 1 to November 15**. Only selected postgraduate programs are available.",
        "जनवरी के सत्र के लिए **1 सितंबर से 15 नवंबर** तक आवेदन कर सकते हैं। यह सत्र सिर्फ़ कुछ पीजी कोर्स के लिए है।",
        "જાન્યુઆરીના સત્ર માટે **1 સપ્ટેમ્બરથી 15 નવેમ્બર** સુધી અરજી કરી શકો છો. આ સત્ર ફક્ત અમુક પીજી અભ્યાસક્રમો માટે છે.",
    ),
    "late": (
        "If seats remain, the university may consider late applications through the waitlist for up to **10 days** after the deadline. Admission isn’t guaranteed.",
        "सीटें खाली होने पर अंतिम तारीख के बाद **10 दिनों** तक वेटिंग लिस्ट के ज़रिए आवेदन पर विचार हो सकता है। प्रवेश की गारंटी नहीं है।",
        "જગ્યા ખાલી હોય તો છેલ્લી તારીખ પછી **10 દિવસ** સુધી વેઇટિંગ લિસ્ટ મારફતે અરજી પર વિચાર થઈ શકે છે. પ્રવેશની ખાતરી નથી.",
    ),
    "when": (
        "Your hall ticket becomes available in the ERP exam module **7 days before exams begin**.",
        "परीक्षा शुरू होने से **7 दिन पहले** आपका हॉल टिकट ERP के परीक्षा सेक्शन में उपलब्ध होता है।",
        "પરીક્ષા શરૂ થવાના **7 દિવસ પહેલાં** તમારી હોલ ટિકિટ ERPના પરીક્ષા વિભાગમાં મળે છે.",
    ),
    "download": (
        "Sign in at `erp.aurelia.edu.example` and select **Examinations → Admit Card**. Check your courses, seat and photo. Clear any library or tuition holds. You need **75% attendance** or an approved waiver.",
        "`erp.aurelia.edu.example` पर लॉग इन करें और **Examinations → Admit Card** चुनें। कोर्स, सीट और फ़ोटो जाँच लें। लाइब्रेरी या फ़ीस से जुड़ी कोई रोक नहीं होनी चाहिए। **75% हाज़िरी** या मंज़ूर की गई छूट ज़रूरी है।",
        "`erp.aurelia.edu.example` પર લૉગ ઇન કરીને **Examinations → Admit Card** પસંદ કરો. વિષયો, બેઠક અને ફોટો તપાસો. લાઇબ્રેરી કે ફી સંબંધિત કોઈ રોક ન હોવી જોઈએ. **75% હાજરી** અથવા મંજૂર થયેલી છૂટ જરૂરી છે.",
    ),
    "minimum": (
        "You need **75% attendance in each course**. Lectures, tutorials and practicals count separately.",
        "हर कोर्स में कम से कम **75% हाज़िरी** ज़रूरी है। लेक्चर, ट्यूटोरियल और प्रैक्टिकल की हाज़िरी अलग-अलग गिनी जाती है।",
        "દરેક વિષયમાં ઓછામાં ઓછી **75% હાજરી** જરૂરી છે. લેક્ચર, ટ્યુટોરિયલ અને પ્રેક્ટિકલની હાજરી અલગ અલગ ગણાય છે.",
    ),
    "approval": (
        "Valid internship NOC requests are approved within **2 working days**.",
        "इंटर्नशिप के लिए सही दस्तावेज़ों के साथ जमा किया गया NOC आवेदन **2 कार्यदिवसों** में मंज़ूर हो जाता है।",
        "ઇન્ટર્નશિપ માટે યોગ્ય દસ્તાવેજો સાથે કરેલી NOC અરજી **2 કામકાજના દિવસોમાં** મંજૂર થાય છે.",
    ),
    "registration": (
        "Placement registration opens in **July** before your final year, in semester 7 for undergraduates and semester 3 for two-year PG programs.",
        "प्लेसमेंट के लिए रजिस्ट्रेशन अंतिम वर्ष से पहले **जुलाई** में खुलता है। स्नातक के लिए यह सातवाँ और दो साल के पीजी कोर्स के लिए तीसरा सेमेस्टर है।",
        "પ્લેસમેન્ટ માટે નોંધણી છેલ્લા વર્ષ પહેલાં **જુલાઈમાં** શરૂ થાય છે. સ્નાતક માટે આ સાતમું અને બે વર્ષના પીજી અભ્યાસક્રમ માટે ત્રીજું સેમેસ્ટર છે.",
    ),
}


def scholarship(text: str, lang: str, history: list[str]) -> str | None:
    i = LANG[lang]
    if re.search(r"appeal|apply|application|अपील|आवेदन|અપીલ|અરજી", text):
        return None
    if detail("sch-02", text) == "review":
        return (
            "Multi-year merit scholarships are reviewed every year after the spring semester results.",
            "एक से ज़्यादा साल की मेरिट स्कॉलरशिप की समीक्षा हर साल स्प्रिंग सेमेस्टर के नतीजे आने के बाद होती है।",
            "એકથી વધુ વર્ષ માટે મળતી મેરિટ સ્કોલરશિપની સમીક્ષા દર વર્ષે સ્પ્રિંગ સેમેસ્ટરનું પરિણામ આવ્યા પછી થાય છે.",
        )[i]
    tier = re.search(DETAILS["sch-02"]["tier"], text)
    if "backlog" == detail("sch-02", text) and not tier:
        tier = next((m for q in reversed(history) if (m := re.search(DETAILS["sch-02"]["tier"], normalize(q)))), None)
    if tier:
        percent = tier[1]
        grade = {"100": "8.50", "50": "8.00", "25": "7.50"}[percent]
        reply = (
            f"To renew the {percent}% tuition scholarship, you need a **CGPA of at least {grade}** and no backlogs.",
            f"{percent}% की स्कॉलरशिप जारी रखने के लिए **कम से कम {grade} CGPA** चाहिए और कोई बैकलॉग नहीं होना चाहिए।",
            f"{percent}%ની સ્કોલરશિપ ચાલુ રાખવા માટે **ઓછામાં ઓછો {grade} CGPA** જોઈએ અને કોઈ બેકલોગ ન હોવો જોઈએ.",
        )[i]
        if percent == "100":
            reply += (" You must also have no disciplinary sanctions.",
                      " आपके ख़िलाफ़ कोई अनुशासनात्मक दंड भी नहीं होना चाहिए।",
                      " તમારી સામે કોઈ શિસ્તભંગની સજા પણ ન હોવી જોઈએ.")[i]
        if detail("sch-02", text) == "backlog":
            return (
                f"Even one active backlog disqualifies you from renewing the {percent}% tuition scholarship.",
                f"एक भी बैकलॉग बाकी है तो आप {percent}% वाली स्कॉलरशिप के नवीनीकरण की शर्त पूरी नहीं करते।",
                f"એક પણ બેકલોગ બાકી હોય તો તમે {percent}%ની સ્કોલરશિપ ચાલુ રાખવાની શરત પૂરી કરતા નથી.",
            )[i]
        return reply
    if detail("sch-02", text) == "backlog":
        return ("Even one active backlog means you don’t meet the merit scholarship renewal criteria.",
                "एक भी बैकलॉग बाकी है तो मेरिट स्कॉलरशिप के नवीनीकरण की शर्त पूरी नहीं होती।",
                "એક પણ બેકલોગ બાકી હોય તો મેરિટ સ્કોલરશિપ ચાલુ રાખવાની શરત પૂરી થતી નથી.")[i]
    return (
        "For merit scholarships, you need **8.50 CGPA for 100%**, **8.00 for 50%** or **7.50 for 25%**, with no backlogs. The 100% award also requires no disciplinary sanctions. For need-based grants, you need **6.50** and must pass all credits.",
        "मेरिट स्कॉलरशिप जारी रखने के लिए न्यूनतम CGPA आपकी फ़ीस में मिलने वाली छूट पर निर्भर करता है।\n\n- **100% छूट** के लिए **8.50** और कोई अनुशासनात्मक दंड नहीं\n- **50% छूट** के लिए **8.00**\n- **25% छूट** के लिए **7.50**\n\nतीनों में कोई बैकलॉग नहीं होना चाहिए। आर्थिक ज़रूरत के आधार पर मिलने वाली सहायता के लिए कम से कम **6.50 CGPA** और सभी क्रेडिट पास करना ज़रूरी है।",
        "મેરિટ સ્કોલરશિપ ચાલુ રાખવા માટે જરૂરી લઘુતમ CGPA ફીમાં મળતી છૂટ પર આધાર રાખે છે.\n\n- **100% છૂટ** માટે **8.50** અને શિસ્તભંગની કોઈ સજા ન હોવી જોઈએ.\n- **50% છૂટ** માટે **8.00**\n- **25% છૂટ** માટે **7.50**\n\nત્રણેય માટે કોઈ બેકલોગ ન હોવો જોઈએ. આર્થિક જરૂરિયાતના આધારે મળતી સહાય માટે ઓછામાં ઓછો **6.50 CGPA** અને બધી ક્રેડિટ પાસ કરવી જરૂરી છે.",
    )[i]


def passage(faq: dict, text: str, lang: str, history: list[str]) -> str | None:
    fid = faq["faq_id"]
    original = SEED.get(fid)
    if not original or not faq["is_demo"] or any(faq[k] != original[k] for k in ("answer", "question")):
        return None
    key = detail(fid, text)
    if not key:
        return None
    if fid == "sch-02":
        return scholarship(text, lang, history) if lang != "en" or key in {"backlog", "review"} else None
    if fid == "adm-02" and re.search(r"refund|cancel|fee|रद्द|फीस|ફી|રદ", text):
        return None
    if fid == "aca-01" and re.search(r"\d|medical|waiver|condonation", text):
        return None
    if fid == "fac-02" and re.search(r"reset|forgot|भूल|રીસેટ|ભૂલી|linux|macos", text):
        return None
    if fid == "fac-01" and re.search(r"vpn|journal|ieee|fine|late fee|renew", text):
        return None
    keys = {"hours": ["weekday", "sunday"], "borrow": ["undergrad", "graduate"],
            "dates": ["fall", "spring"]}.get(key, [key])
    if fid == "fac-01" and key == "exams" and re.search(DETAILS[fid]["hours"], text):
        keys = ["weekday", "sunday", "exams"]
    if fid == "exm-01" and key == "download":
        keys = ["when", "download"]
    return " ".join(PASSAGES[k][LANG[lang]] for k in keys)
