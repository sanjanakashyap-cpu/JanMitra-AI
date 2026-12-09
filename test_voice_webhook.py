"""Simulate a WhatsApp voice note: serve a local WAV and POST it to the webhook."""
import sys
import threading
import time
import functools
import http.server
import urllib.request
import urllib.parse

sys.stdout.reconfigure(encoding="utf-8")

AUDIO = r"C:\Users\Muskan\AppData\Local\Temp\opencode\test_voice_en.wav"
BASE = f"http://127.0.0.1:{sys.argv[1] if len(sys.argv) > 1 else '8002'}"
MEDIA_PORT = 8093


def wait_for_server():
    deadline = time.time() + 600
    while time.time() < deadline:
        try:
            urllib.request.urlopen(f"{BASE}/docs", timeout=5)
            return True
        except Exception:
            time.sleep(5)
    return False


handler = functools.partial(
    http.server.SimpleHTTPRequestHandler,
    directory=r"C:\Users\Muskan\AppData\Local\Temp\opencode",
)
httpd = http.server.ThreadingHTTPServer(("127.0.0.1", MEDIA_PORT), handler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
print(f"Fake media server on http://127.0.0.1:{MEDIA_PORT}/test_voice_en.wav")

if not wait_for_server():
    print("Server did not come up in time.")
    sys.exit(1)
print("Server is up.")


def post(fields):
    data = urllib.parse.urlencode(fields).encode()
    req = urllib.request.Request(
        f"{BASE}/webhook", data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    start = time.time()
    with urllib.request.urlopen(req, timeout=600) as resp:
        body = resp.read().decode("utf-8")
    print(f"[{time.time() - start:.1f}s] -> {body[:400]}\n")


post({
    "Body": "",
    "From": "whatsapp:+910000000000",
    "To": "whatsapp:+17372508034",
    "MediaUrl0": f"http://127.0.0.1:{MEDIA_PORT}/test_voice_en.wav",
    "MediaContentType0": "audio/ogg",
})
