"""Test the browser /voice endpoint with a locally synthesized WAV."""
import sys
import time
import requests

sys.stdout.reconfigure(encoding="utf-8")
BASE = f"http://127.0.0.1:{sys.argv[1] if len(sys.argv) > 1 else '8002'}"
AUDIO = r"C:\Users\Muskan\AppData\Local\Temp\opencode\test_voice_en.wav"

deadline = time.time() + 600
while True:
    try:
        requests.get(f"{BASE}/health", timeout=5)
        break
    except Exception:
        if time.time() > deadline:
            sys.exit("Server did not come up in time.")
        time.sleep(5)

with open(AUDIO, "rb") as f:
    resp = requests.post(
        f"{BASE}/voice",
        files={"audio": ("voice.webm", f, "audio/webm")},
        data={"language": "en"},
        timeout=180,
    )
print("HTTP", resp.status_code)
print("transcription:", resp.json().get("transcription"))
print("answer:", resp.json().get("response", "")[:300])
print("sources:", len(resp.json().get("sources", [])))
