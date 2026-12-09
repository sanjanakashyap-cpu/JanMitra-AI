"""Test greetings on a running server."""
import sys
import time
import urllib.request
import urllib.parse

sys.stdout.reconfigure(encoding="utf-8")
BASE = f"http://127.0.0.1:{sys.argv[1] if len(sys.argv) > 1 else '8000'}"

deadline = time.time() + 600
while True:
    try:
        urllib.request.urlopen(f"{BASE}/health", timeout=5)
        break
    except Exception:
        if time.time() > deadline:
            sys.exit("Server did not come up in time.")
        time.sleep(5)


def post(text):
    data = urllib.parse.urlencode({
        "Body": text,
        "From": "whatsapp:+910000000000",
        "To": "whatsapp:+17372508034",
    }).encode()
    req = urllib.request.Request(
        f"{BASE}/webhook", data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    with urllib.request.urlopen(req, timeout=600) as resp:
        body = resp.read().decode("utf-8")
    print(f"Q: {text!r}\n-> {body[:300]}\n")


for text in ["hiii jan mitra", "hi jan mitra ai", "hii", "नमस्ते जनमित्र"]:
    post(text)
