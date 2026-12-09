"""Search PDFs for eligibility/benefit/document/application snippets."""
import sys, os, re, pypdf
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

targets = {
    "pm_jay.pdf": ["objective", "eligible", "coverage", "cashless", "Rs.5", "5 lakh", "benefit package"],
    "pmay_g.pdf": ["Aim and Objective", "unit assistance", "eligible", "Rs.1.30", "1.30 lakh", "120 days", "beneficiary"],
    "PM_Ujjwala_Yojana_Complete_Guide.pdf": ["Eligibility Criteria", "How to Apply", "Application Process", "document"],
    "pm_kisan.pdf": ["eligib", "exclusion", "how to apply", "documents", "portal"],
}
for name, terms in targets.items():
    r = pypdf.PdfReader(os.path.join("schemes", name))
    print("=" * 25, name)
    shown = 0
    for i, page in enumerate(r.pages):
        text = " ".join((page.extract_text() or "").split())
        for term in terms:
            idx = text.lower().find(term.lower())
            if idx >= 0:
                snippet = text[max(0, idx - 100): idx + 550]
                print(f"[p{i+1} ~{term}] {snippet}")
                shown += 1
                break
        if shown >= 8:
            break
    print()
