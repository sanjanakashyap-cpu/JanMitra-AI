"""Verify Tamil/Telugu/Kannada questions end-to-end via the webhook.

Uses a dummy sender so the real user's WhatsApp session memory is untouched.
"""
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
    print(f"[{time.time() - start:.1f}s] {message}")
    print("   ->", body[:400])
    print()


post("பிஎம் கிசான் திட்டம் என்றால் என்ன?")     # Tamil:  What is PM-Kisan?
post("పీఎం కిసాన్ పథకం అంటే ఏమిటి?")          # Telugu: What is PM-Kisan?
post("ಪಿಎಂ ಕಿಸಾನ್ ಯೋಜನೆ ಎಂದರೇನು?")              # Kannada: What is PM-Kisan?
