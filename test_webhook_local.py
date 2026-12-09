"""Simulate a Twilio webhook POST to the local /webhook endpoint."""
import time
import sys
import urllib.request
import urllib.parse

# Windows console can't print Devanagari by default; force UTF-8
sys.stdout.reconfigure(encoding="utf-8")

BASE = f"http://127.0.0.1:{sys.argv[1] if len(sys.argv) > 1 else 8000}/webhook"

# Wait for the server to finish loading models (up to ~8 minutes on first run)
deadline = time.time() + 480
while True:
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{sys.argv[1] if len(sys.argv) > 1 else 8000}/docs", timeout=5)
        print("Server is up.")
        break
    except Exception:
        if time.time() > deadline:
            print("Server did not come up in time.")
            sys.exit(1)
        time.sleep(5)


def post(message):
    data = urllib.parse.urlencode({
        "Body": message,
        "From": "whatsapp:+919148551418",
        "To": "whatsapp:+17372508034",
    }).encode()
    req = urllib.request.Request(
        BASE, data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    start = time.time()
    with urllib.request.urlopen(req, timeout=600) as resp:
        body = resp.read().decode("utf-8")
    print(f"--- took {time.time() - start:.1f}s ---")
    print(body)


print("\n=== Test 1: greeting ===")
post("नमस्ते")

print("\n=== Test 2: Hindi scheme question ===")
post("पीएम किसान योजना क्या है?")
