"""Add benefit-specific canonical questions to the normalizer."""
import io
p = "app.py"
s = io.open(p, encoding="utf-8", newline="").read()

old = '''_OTHER_QUESTION_CUES = re.compile(
'''
new = '''_BENEFIT_CUES = re.compile(
    r"\\b(paisa|kitna|money|amount|labh|benefit|payment|financial|rs|rupees)\\b",
    re.I,
)
_BENEFIT_QUESTIONS = {
    "pm_kisan": "What is the financial benefit under PM-KISAN and how is it paid?",
    "pm_jay": "What are the benefits and coverage under PM-JAY?",
    "pm_ujjwala": "What financial assistance and benefits are provided under PM Ujjwala Yojana?",
    "pmay_g": "What financial assistance and benefits are provided under PMAY-G?",
}
_OTHER_QUESTION_CUES = re.compile(
'''
assert s.count(old) == 1
s = s.replace(old, new, 1)

old2 = '''            if _OTHER_QUESTION_CUES.search(normalized):
                return q
            return _CANONICAL_QUESTIONS[scheme]
'''
new2 = '''            if _OTHER_QUESTION_CUES.search(normalized):
                if _BENEFIT_CUES.search(normalized):
                    return _BENEFIT_QUESTIONS[scheme]
                return q
            return _CANONICAL_QUESTIONS[scheme]
'''
assert s.count(old2) == 1
s = s.replace(old2, new2, 1)

io.open(p, "w", encoding="utf-8", newline="").write(s)
print("Added benefit question normalization")
