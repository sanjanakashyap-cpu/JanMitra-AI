"""Benchmark quantized NLLB translation speed with different thread counts."""
import sys
import time
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

sys.stdout.reconfigure(encoding="utf-8")

TEXT = (
    "PM-KISAN is intended for eligible landholding farmer families "
    "having cultivable land."
)

print("Default torch threads:", torch.get_num_threads())
print("Inter-op threads:", torch.get_num_interop_threads())
print("CPU count:", torch.get_num_threads())

print("Loading NLLB ...")
tok = AutoTokenizer.from_pretrained("facebook/nllb-200-distilled-600M")
model = AutoModelForSeq2SeqLM.from_pretrained("facebook/nllb-200-distilled-600M")
model = torch.ao.quantization.quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8)
model.eval()
print("Loaded (quantized).")


def translate(n_threads=None):
    if n_threads:
        torch.set_num_threads(n_threads)
    inputs = tok(TEXT, return_tensors="pt", truncation=True, max_length=512)
    tok.src_lang = "eng_Latn"
    start = time.time()
    with torch.no_grad():
        out = model.generate(
            **inputs,
            forced_bos_token_id=tok.convert_tokens_to_ids("hin_Deva"),
            num_beams=1,
            max_new_tokens=60,
        )
    elapsed = time.time() - start
    hindi = tok.batch_decode(out, skip_special_tokens=True)[0]
    n_tokens = out.shape[1]
    print(f"threads={torch.get_num_threads()}: {elapsed:.1f}s "
          f"({n_tokens} tokens, {n_tokens / elapsed:.1f} tok/s)")
    print("   ", hindi)


translate()           # default threads, warm-up run
translate()           # warm cache/CPU
translate(4)
translate(8)
