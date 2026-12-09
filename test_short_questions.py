"""Verify bare scheme questions now produce real answers, and specific questions stay intact."""
import sys
import time
import requests

sys.stdout.reconfigure(encoding="utf-8")
BASE = "http://127.0.0.1:8002"
deadline = time.time() + 600
while True:
    try:
        requests.get(BASE + "/health", timeout=5)
        break
    except Exception:
        if time.time() > deadline:
            sys.exit("Server not up")
        time.sleep(5)

for q in ["PM-JAY?", "PM Jai Andare Yenu", "PM-KISAN?", "Ujjwala?",
          "kisan yojana kitna paisa milta hai?", "Who is eligible for PM-JAY?"]:
    r = requests.get(BASE + "/test", params={"query": q, "language": "en"}, timeout=300)
    d = r.json()
    print("Q:", q)
    print("A:", d.get("response", "")[:380])
    print()
