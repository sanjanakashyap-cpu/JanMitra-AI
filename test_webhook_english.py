"""Time an English webhook request to isolate where the delay is."""
import sys
import time
import urllib.request
import urllib.parse

sys.stdout.reconfigure(encoding="utf-8")


def post(message):
    data = urllib.parse.urlencode({
        "Body": message,
        "From": "whatsapp:+919148551418",
        "To": "whatsapp:+17372508034",
    }).encode()
    req = urllib.request.Request(
        "http://127.0.0.1:8000/webhook", data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    start = time.time()
    with urllib.request.urlopen(req, timeout=600) as resp:
        body = resp.read().decode("utf-8")
    print(f"took {time.time() - start:.1f}s")
    print(body[:400])


post("What is PM-KISAN scheme and who is eligible?")
