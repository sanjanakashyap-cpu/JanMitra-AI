"""Add structured, PDF-sourced overview cards for generic scheme questions."""
import io

p = "app.py"
s = io.open(p, encoding="utf-8", newline="").read()

anchor = '''def expand_short_scheme_question(question):
'''
assert s.count(anchor) == 1

block = '''# Structured overview cards for generic "What is <scheme>?" questions.
# Each fact is taken from the PDFs in /schemes (see frontend/src/data/schemes.js).
# Specific questions (eligibility, documents, how to apply, etc.) still go
# through the RAG pipeline unchanged.
_SCHEME_OVERVIEWS = {
    "pm_jay": {
        "en": """Ayushman Bharat - Pradhan Mantri Jan Arogya Yojana (PM-JAY) is the Government of India's health protection scheme. Its main objective is to provide cashless treatment facilities in hospitals to eligible beneficiaries.

Objectives:
1. Provide quality healthcare services to poor and vulnerable families.
2. Reduce the financial burden arising from medical treatment.
3. Make treatment easily accessible to eligible people in hospitals.

Benefits:
1. Cashless hospitalisation facility.
2. Coverage of hospitalisation and treatment costs.
3. Coverage of pre- and post-hospitalisation expenses.
4. Follow-up care facilities.
5. Facilities related to newborn children.""",
        "kn": """ಆಯುಷ್ಮಾನ್ ಭಾರತ್ - ಪ್ರಧಾನ ಮಂತ್ರಿ ಜನ ಆರೋಗ್ಯ ಯೋಜನೆ (PM-JAY) ಭಾರತ ಸರ್ಕಾರದ ಆರೋಗ್ಯ ರಕ್ಷಣಾ ಯೋಜನೆಯಾಗಿದೆ. ಅರ್ಹ ಫಲಾನುಭವಿಗಳಿಗೆ ಆಸ್ಪತ್ರೆಗಳಲ್ಲಿ ನಗದುರಹಿತ ಚಿಕಿತ್ಸಾ ಸೌಲಭ್ಯಗಳನ್ನು ಒದಗಿಸುವುದು ಇದರ ಮುಖ್ಯ ಉದ್ದೇಶವಾಗಿದೆ.

ಉದ್ದೇಶಗಳು (Objectives):
1. ಬಡ ಮತ್ತು ಅರ್ಹ ಕುಟುಂಬಗಳಿಗೆ ಉತ್ತಮ ಆರೋಗ್ಯ ಸೇವೆಗಳನ್ನು ಒದಗಿಸುವುದು.
2. ವೈದ್ಯಕೀಯ ಚಿಕಿತ್ಸೆಯಿಂದ ಉಂಟಾಗುವ ಆರ್ಥಿಕ ಹೊರೆಯನ್ನು ಕಡಿಮೆ ಮಾಡುವುದು.
3. ಅರ್ಹ ಜನರಿಗೆ ಆಸ್ಪತ್ರೆಗಳಲ್ಲಿ ಸುಲಭವಾಗಿ ಚಿಕಿತ್ಸೆ ದೊರೆಯುವಂತೆ ಮಾಡುವುದು.

ಪ್ರಯೋಜನಗಳು (Benefits):
1. ನಗದುರಹಿತ ಆಸ್ಪತ್ರೆಗೆ ದಾಖಲಾತಿ ಸೌಲಭ್ಯ.
2. ಆಸ್ಪತ್ರೆಗೆ ದಾಖಲಾತಿ ಮತ್ತು ಚಿಕಿತ್ಸೆಯ ವೆಚ್ಚಗಳ ಕವರೇಜ್.
3. ಆಸ್ಪತ್ರೆ ದಾಖಲಾತಿಗೆ ಮುಂಚಿನ ಮತ್ತು ನಂತರದ ವೆಚ್ಚಗಳ ಕವರೇಜ್.
4. ನಂತರದ ಆರೈಕೆ ಸೌಲಭ್ಯಗಳು.
5. ನವಜಾತ ಶಿಶುಗಳಿಗೆ ಸಂಬಂಧಿಸಿದ ಸೌಲಭ್ಯಗಳು.""",
    },
    "pm_kisan": {
        "en": """Pradhan Mantri Kisan Samman Nidhi (PM-KISAN) is a Central Sector Scheme that provides income support to all landholding farmers' families in the country having cultivable land.

Objectives:
1. Supplement the financial needs of landholding farmer families for inputs, crop health and domestic needs.
2. Provide income support through direct benefit transfer.

Benefits:
1. Rs. 6,000 per year is released directly into the bank accounts of eligible farmers.
2. The amount is paid in three equal instalments of Rs. 2,000 every four months.
3. Payment is made under Direct Benefit Transfer mode, subject to exclusions.""",
        "kn": """ಪ್ರಧಾನ ಮಂತ್ರಿ ಕಿಸಾನ್ ಸಮ್ಮಾನ್ ನಿಧಿ (PM-KISAN) ಕೃಷಿಯೋಗ್ಯ ಭೂಮಿ ಹೊಂದಿರುವ ದೇಶದ ಎಲ್ಲಾ ಭೂಮಾಲೀಕ ಕೃಷಿ ಕುಟುಂಬಗಳಿಗೆ ಆದಾಯ ಬೆಂಬಲ ನೀಡುವ ಕೇಂದ್ರ ವಲಯ ಯೋಜನೆಯಾಗಿದೆ.

ಉದ್ದೇಶಗಳು (Objectives):
1. ಕೃಷಿ ಇನ್ಪುಟ್ಗಳು, ಬೆಳೆ ಆರೋಗ್ಯ ಮತ್ತು ಗೃಹ ಅಗತ್ಯಗಳಿಗಾಗಿ ಭೂಮಾಲೀಕ ಕೃಷಿ ಕುಟುಂಬಗಳ ಆರ್ಥಿಕ ಅಗತ್ಯಗಳನ್ನು ಪೂರೈಸುವುದು.
2. ನೇರ ಪ್ರಯೋಜನ ವರ್ಗಾವಣೆಯ ಮೂಲಕ ಆದಾಯ ಬೆಂಬಲ ಒದಗಿಸುವುದು.

ಪ್ರಯೋಜನಗಳು (Benefits):
1. ಅರ್ಹ ರೈತರ ಬ್ಯಾಂಕ್ ಖಾತೆಗಳಿಗೆ ಪ್ರತಿ ವರ್ಷ ರೂ. 6,000 ನೇರವಾಗಿ ಜಮಾ ಮಾಡಲಾಗುತ್ತದೆ.
2. ಈ ಮೊತ್ತವನ್ನು ಪ್ರತಿ ನಾಲ್ಕು ತಿಂಗಳಿಗೊಮ್ಮೆ ರೂ. 2,000 ರ ಮೂರು ಸಮಾನ ಕಂತುಗಳಲ್ಲಿ ನೀಡಲಾಗುತ್ತದೆ.
3. ಪಾವತಿಯು ನೇರ ಪ್ರಯೋಜನ ವರ್ಗಾವಣೆಯಡಿಯಲ್ಲಿ, ಹೊರಗಿಡುವಿಕೆಗಳಿಗೆ ಒಳಪಟ್ಟು ನಡೆಯುತ್ತದೆ.""",
    },
    "pm_ujjwala": {
        "en": """Pradhan Mantri Ujjwala Yojana (Ujjwala 2.0) provides deposit-free LPG connections to eligible adult women from disadvantaged households.

Objectives:
1. Provide clean cooking fuel to households through public-sector oil marketing companies.
2. Reduce dependence on traditional fuels and protect the health of women and children.

Benefits:
1. Government cash assistance of Rs. 2,050 for a 14.2 kg connection and Rs. 1,300 for a 5 kg connection.
2. Free first LPG refill and gas stove under Ujjwala 2.0.
3. Targeted refill subsidy of Rs. 300 per cylinder, up to 9 refills a year through DBT.""",
        "kn": """ಪ್ರಧಾನ ಮಂತ್ರಿ ಉಜ್ವಲ ಯೋಜನೆ (Ujjwala 2.0) ಅನನುಕೂಲಕರ ಕುಟುಂಬಗಳ ಅರ್ಹ ವಯಸ್ಕ ಮಹಿಳೆಯರಿಗೆ ಠೇವಣಿ-ಮುಕ್ತ ಎಲ್ಪಿಜಿ ಸಂಪರ್ಕಗಳನ್ನು ಒದಗಿಸುತ್ತದೆ.

ಉದ್ದೇಶಗಳು (Objectives):
1. ಸಾರ್ವಜನಿಕ ವಲಯದ ತೈಲ ಮಾರಾಟ ಕಂಪನಿಗಳ ಮೂಲಕ ಮನೆಗಳಿಗೆ ಸ್ವಚ್ಛ ಅಡುಗೆ ಇಂಧನ ಒದಗಿಸುವುದು.
2. ಸಾಂಪ್ರದಾಯಿಕ ಇಂಧನದ ಮೇಲಿನ ಅವಲಂಬನೆ ಕಡಿಮೆ ಮಾಡಿ ಮಹಿಳೆಯರು ಮತ್ತು ಮಕ್ಕಳ ಆರೋಗ್ಯ ರಕ್ಷಿಸುವುದು.

ಪ್ರಯೋಜನಗಳು (Benefits):
1. 14.2 ಕೆಜಿ ಸಂಪರ್ಕಕ್ಕೆ ರೂ. 2,050 ಮತ್ತು 5 ಕೆಜಿ ಸಂಪರ್ಕಕ್ಕೆ ರೂ. 1,300 ಸರ್ಕಾರಿ ನಗದು ಸಹಾಯ.
2. ಉಜ್ವಲ 2.0 ಅಡಿಯಲ್ಲಿ ಮೊದಲ ಎಲ್ಪಿಜಿ ರಿಫಿಲ್ ಮತ್ತು ಗ್ಯಾಸ್ ಸ್ಟೌವ್ ಉಚಿತ.
3. ಪ್ರತಿ ಸಿಲಿಂಡರ್ಗೆ ರೂ. 300 ರ ಗುರಿ ಸಬ್ಸಿಡಿ, ವರ್ಷಕ್ಕೆ 9 ರಿಫಿಲ್ಗಳವರೆಗೆ ಡಿಬಿಟಿ ಮೂಲಕ.""",
    },
    "pmay_g": {
        "en": """Pradhan Mantri Awaas Yojana - Gramin (PMAY-G) aims to provide pucca houses with basic amenities to all eligible houseless households and households living in kutcha and dilapidated houses in rural areas.

Objectives:
1. Provide pucca houses with basic amenities to eligible rural households.
2. Work towards the objective of 'Housing for All'.

Benefits:
1. Unit assistance of Rs. 1.20 lakh in plains and Rs. 1.30 lakh in hill states, North-Eastern states and difficult areas.
2. House size of 25 sq. m. with a hygienic cooking space.
3. Entitlement to 90/95 person-days of unskilled labour under MGNREGS.""",
        "kn": """ಪ್ರಧಾನ ಮಂತ್ರಿ ಆವಾಸ್ ಯೋಜನೆ - ಗ್ರಾಮೀಣ (PMAY-G) ಗ್ರಾಮೀಣ ಪ್ರದೇಶಗಳಲ್ಲಿ ವಾಸವಿಲ್ಲದ ಮತ್ತು ಕಚ್ಚಾ/ಹಾಳಾದ ಮನೆಗಳಲ್ಲಿ ವಾಸಿಸುವ ಅರ್ಹ ಕುಟುಂಬಗಳಿಗೆ ಮೂಲ ಸೌಕರ್ಯಗಳೊಂದಿಗೆ ಪಕ್ಕಾ ಮನೆಗಳನ್ನು ಒದಗಿಸುವ ಗುರಿಯನ್ನು ಹೊಂದಿದೆ.

ಉದ್ದೇಶಗಳು (Objectives):
1. ಅರ್ಹ ಗ್ರಾಮೀಣ ಕುಟುಂಬಗಳಿಗೆ ಮೂಲ ಸೌಕರ್ಯಗಳೊಂದಿಗೆ ಪಕ್ಕಾ ಮನೆ ಒದಗಿಸುವುದು.
2. 'ಎಲ್ಲರಿಗೂ ವಸತಿ' ಎಂಬ ಗುರಿಯತ್ತ ಕೆಲಸ ಮಾಡುವುದು.

ಪ್ರಯೋಜನಗಳು (Benefits):
1. ಸಮತಟ್ಟು ಪ್ರದೇಶಗಳಲ್ಲಿ ರೂ. 1.20 ಲಕ್ಷ ಮತ್ತು ಬೆಟ್ಟದ ರಾಜ್ಯಗಳು, ಈಶಾನ್ಯ ರಾಜ್ಯಗಳು ಹಾಗೂ ಕಷ್ಟಕರ ಪ್ರದೇಶಗಳಲ್ಲಿ ರೂ. 1.30 ಲಕ್ಷ ಘಟಕ ಸಹಾಯ.
2. ನೈರ್ಮಲ್ಯ ಅಡುಗೆ ಸ್ಥಳದೊಂದಿಗೆ 25 ಚ.ಮೀ. ಮನೆ ಗಾತ್ರ.
3. ಎಂಜಿಎನ್ಆರ್ಇಜಿಎಸ್ ಅಡಿಯಲ್ಲಿ 90/95 ಕೂಲಿ ದಿನಗಳ ಹಕ್ಕು.""",
    },
}


def get_scheme_overview(question, lang):
    """Return a structured overview card for generic scheme questions."""
    expanded = expand_short_scheme_question(question)
    for scheme, canonical in _CANONICAL_QUESTIONS.items():
        if expanded == canonical:
            texts = _SCHEME_OVERVIEWS.get(scheme, {})
            return texts.get(lang) or texts.get("en")
    return None


'''

s = s.replace(anchor, block + anchor, 1)
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("Inserted structured overview cards")
