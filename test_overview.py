"""Check structured overview answers."""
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

for lang in ["kn", "en"]:
    r = requests.get(
        BASE + "/test",
        params={"query": "PM-JAY ಯೋಜನೆ ಎಂದರೇನು?", "language": lang},
        timeout=300,
    )
    d = r.json()
    print("=== language param:", lang, " detected language:", d.get("language"))
    print(d.get("response", "")[:900])
    print()
