"""Dump verified snippets from the scheme PDFs for the catalog data file."""
import sys
import os
import pypdf

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

files = [
    "pm_kisan.pdf", "pm_jay.pdf",
    "PM_Ujjwala_Yojana_Complete_Guide.pdf", "pmay_g.pdf",
]
for name in files:
    path = os.path.join("schemes", name)
    reader = pypdf.PdfReader(path)
    print("=" * 30, name, "pages:", len(reader.pages))
    for i in range(min(3, len(reader.pages))):
        text = " ".join((reader.pages[i].extract_text() or "").split())
        print(f"[p{i+1}] {text[:900]}")
    print()
