"""Spot-check: varied phrasings across the 4 schemes via the webhook."""
import sys
import time
import urllib.request
import urllib.parse

sys.stdout.reconfigure(encoding="utf-8")

PORT = sys.argv[1] if len(sys.argv) > 1 else "8000"
BASE = f"http://127.0.0.1:{PORT}"


def post(message):
    data = urllib.parse.urlencode({
        "Body": message,
        "From": "whatsapp:+910000000000",   # dummy sender (isolated session)
        "To": "whatsapp:+17372508034",
    }).encode()
    req = urllib.request.Request(
        f"{BASE}/webhook", data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    start = time.time()
    with urllib.request.urlopen(req, timeout=600) as resp:
        body = resp.read().decode("utf-8")
    print(f"[{time.time() - start:.1f}s] Q: {message}")
    print("   ->", body[:350])
    print()


post("What documents are required for Ujjwala Yojana?")
post("Ayushman Bharat me kaun eligible nahi hai?")   # romanized Hindi
post("PMAY-G में घर कैसे मिलेगा?")                    # how to get a house
post("kisan yojana kitna paisa milta hai?")          # informal, no "PM"
