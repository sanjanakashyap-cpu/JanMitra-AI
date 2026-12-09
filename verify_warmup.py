"""Start the server, wait for the RAG warm-up line, then shut it down."""
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")

proc = subprocess.Popen(
    [r".\venv\Scripts\python.exe", "-u", "-m", "uvicorn",
     "app:app", "--host", "127.0.0.1", "--port", "8002"],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    encoding="utf-8",
    errors="replace",
)

lines = []
warmed = False
deadline = time.time() + 420
while time.time() < deadline:
    line = proc.stdout.readline()
    if not line:
        break
    lines.append(line.rstrip())
    if "RAG pipeline warmed up" in line or "RAG warm-up failed" in line:
        warmed = "warmed up" in line
        break

proc.terminate()
try:
    proc.wait(timeout=30)
except Exception:
    proc.kill()

for l in lines[-10:]:
    print(l)
print("RESULT:", "WARM-UP OK" if warmed else "WARM-UP NOT CONFIRMED")
