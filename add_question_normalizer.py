"""Insert bare-question normalization after detect_scheme()."""
import io
path = "app.py"
with io.open(path, encoding="utf-8", newline="") as f:
    content = f.read()

marker = '''    return None



# ==================================================
'''
assert content.count(marker) == 1, content.count(marker)

block = '''    return None


# A bare scheme name (e.g. "PM-JAY?") makes FLAN-T5 fail its grounding
# check and return a raw, duplicated PDF passage. Expanding only these
# name-only questions into a complete question fixes the answer quality.
# This is delivery-layer input normalization; retrieval, context building,
# the model and its fallbacks are untouched.
_CANONICAL_QUESTIONS = {
    "pm_kisan": "What is PM-KISAN scheme and what are its objectives and benefits?",
    "pm_jay": "What is PM-JAY scheme and what are its objectives and benefits?",
    "pm_ujjwala": "What is PM Ujjwala Yojana and what are its objectives and benefits?",
    "pmay_g": "What is PMAY-G scheme and what are its objectives and benefits?",
}
_SCHEME_NAME_PATTERNS = [
    ("pm_kisan", r"\\b(pm[\\s-]*kisan|pmkisan|kisan samman nidhi|pradhan mantri kisan|kisan yojana)\\b"),
    ("pm_jay", r"\\b(pm[\\s-]*jay|pm[\\s-]*jai|pmjay|ayushman bharat|ayushman)\\b"),
    ("pm_ujjwala", r"\\b(ujjwala|pmuy|pm[\\s-]*ujjwala)\\b"),
    ("pmay_g", r"\\b(pmay|pmay[\\s-]*g|awas|awass|housing scheme)\\b"),
]
_OTHER_QUESTION_CUES = re.compile(
    r"\\b(who|how|why|when|where|which|eligib|benefit|document|apply|"
    r"amount|paisa|labh|money|payment|exclusion|income|list)\\b",
    re.I,
)


def expand_short_scheme_question(question):
    """Turn a bare scheme name into a full question; keep real questions."""
    q = (question or "").strip()
    if not q or len(q.split()) > 7:
        return q
    normalized = re.sub(r"[^a-z0-9 ]+", " ", q.lower()).strip()
    for scheme, pattern in _SCHEME_NAME_PATTERNS:
        if re.search(pattern, normalized):
            # Questions asking for eligibility/documents/benefits/etc. must
            # stay exactly as asked (e.g. "kisan yojana kitna paisa milta hai?")
            if _OTHER_QUESTION_CUES.search(normalized):
                return q
            return _CANONICAL_QUESTIONS[scheme]
    return q



# ==================================================
'''

content = content.replace(marker, block, 1)
with io.open(path, "w", encoding="utf-8", newline="") as f:
    f.write(content)
print("Inserted question normalizer")
