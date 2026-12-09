"""Test /voice using the real browser recording saved in temp."""
import sys
import time
import requests

sys.stdout.reconfigure(encoding="utf-8")
BASE = f"http://127.0.0.1:{sys.argv[1] if len(sys.argv) > 1 else '8002'}"
AUDIO = r"C:\Users\Muskan\AppData\Local\Temp\janmitra_browser_voice.webm"

deadline = time.time() + 600
while True:
    try:
        requests.get(f"{BASE}/health", timeout=5)
        break
    except Exception:
        if time.time() > deadline:
            sys.exit("Server did not come up in time.")
        time.sleep(5)

for lang in ["auto", "kn"]:
    with open(AUDIO, "rb") as f:
        resp = requests.post(
            f"{BASE}/voice",
            files={"audio": ("voice.webm", f, "audio/webm")},
            data={"language": lang},
            timeout=180,
        )
    data = resp.json()
    print(f"--- language={lang} HTTP {resp.status_code}")
    print("transcription:", data.get("transcription"))
    print("answer language:", data.get("language"))
    print("answer:", data.get("response", "")[:400])
    print("sources:", data.get("sources", [])[:3])
    print()
