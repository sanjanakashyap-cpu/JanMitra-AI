"""Benchmark opus-mt-en-hi vs the NLLB translation speed."""
import sys
import time
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

sys.stdout.reconfigure(encoding="utf-8")

TEXT = (
    "PM-KISAN is intended for eligible landholding farmer families having "
    "cultivable land, subject to the scheme's exclusion criteria. "
    "Not every landholder automatically qualifies; the exclusions and "
    "land-record conditions in the official guidelines must be checked."
)

print("Loading Helsinki-NLP/opus-mt-en-hi ...")
tok = AutoTokenizer.from_pretrained("Helsinki-NLP/opus-mt-en-hi")
model = AutoModelForSeq2SeqLM.from_pretrained("Helsinki-NLP/opus-mt-en-hi")
model.eval()
print("Loaded.")

inputs = tok(TEXT, return_tensors="pt", truncation=True, max_length=512)
start = time.time()
with torch.no_grad():
    out = model.generate(**inputs, num_beams=1, max_new_tokens=256)
elapsed = time.time() - start
hindi = tok.batch_decode(out, skip_special_tokens=True)[0]

print(f"Translation time: {elapsed:.1f}s")
print("Output:", hindi)
