"""Time fresh + repeat questions on a warm server (steady-state latency)."""
import sys
import time
import urllib.request
import urllib.parse

sys.stdout.reconfigure(encoding="utf-8")

# Wait for the server to finish loading models
deadline = time.time() + 480
while True:
    try:
        urllib.request.urlopen("http://127.0.0.1:8001/docs", timeout=5)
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
        "http://127.0.0.1:8001/webhook", data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    start = time.time()
    with urllib.request.urlopen(req, timeout=600) as resp:
        body = resp.read().decode("utf-8")
    print(f"took {time.time() - start:.1f}s -> {body[:220]}")


post("PM-JAY योजना क्या है?")          # fresh question (steady-state timing)
post("PM-JAY योजना क्या है?")          # repeat (cache)
post("पीएम किसान योजना क्या है?")      # previously cached from earlier test run
