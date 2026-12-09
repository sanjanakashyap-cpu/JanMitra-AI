"""Test the /speak endpoint in four languages."""
import sys
import time
import requests

sys.stdout.reconfigure(encoding="utf-8")
BASE = f"http://127.0.0.1:{sys.argv[1] if len(sys.argv) > 1 else '8002'}"

deadline = time.time() + 600
while True:
    try:
        requests.get(f"{BASE}/health", timeout=5)
        break
    except Exception:
        if time.time() > deadline:
            sys.exit("Server did not come up in time.")
        time.sleep(5)

cases = [
    ("Kannada", "ಪಿಎಂ ಜಯ ಯೋಜನೆ ಎಂದರೇನು?"),
    ("Hindi", "पीएम किसान योजना क्या है?"),
    ("Tamil", "பிஎம் கிசான் திட்டம் என்றால் என்ன?"),
    ("Telugu", "పీఎం కిసాన్ పథకం అంటే ఏమిటి?"),
]
for lang, text in cases:
    t = time.time()
    r = requests.post(
        f"{BASE}/speak",
        data={"text": text, "language": lang},
        timeout=120,
    )
    print(f"{lang}: HTTP {r.status_code}, {len(r.content)} bytes, {time.time()-t:.1f}s, type={r.headers.get('content-type')}")
