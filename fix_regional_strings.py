"""Fix corrupted Tamil/Telugu ack & welcome strings in app.py (line-targeted)."""
import io

path = "app.py"
with io.open(path, encoding="utf-8") as f:
    lines = f.readlines()

# Find the dict lines by content markers instead of hard-coded numbers.
for i, line in enumerate(lines):
    if '"ta": "\\u0c89' in line:      # corrupted Tamil ack
        lines[i] = '            "ta": "\u0b89\u0b99\u0bcd\u0b95\u0bb3\u0bcd \u0b95\u0bc7\u0bb3\u0bcd\u0bb5\u0bbf \u0b95\u0bbf\u0b9f\u0bc8\u0ba4\u0bcd\u0ba4\u0ba4\u0bc1. JanMitra AI \u0baa\u0ba4\u0bbf\u0bb2\u0bc8 \u0ba4\u0baf\u0bbe\u0bb0\u0bbf\u0b95\u0bcd\u0b95\u0bbf\u0bb1\u0ba4\u0bc1.",\n'
    elif '"te": "\\u0cae' in line:    # corrupted Telugu ack
        lines[i] = '            "te": "\u0c2e\u0c40 \u0c2a\u0c4d\u0c30\u0c36\u0c4d\u0c28 \u0c05\u0c02\u0c26\u0c3f\u0c02\u0c26\u0c3f. JanMitra AI \u0c38\u0c2e\u0c3e\u0c27\u0c3e\u0c28\u0c02 \u0c38\u0c3f\u0c26\u0c4d\u0c27\u0c02 \u0c1a\u0c47\u0c38\u0c4d\u0c24\u0c4b\u0c02\u0c26\u0c3f.",\n'
    elif '"ta": "\\u0bb5' in line:    # corrupted Tamil welcome
        lines[i] = '            "ta": "\u0bb5\u0ba3\u0b95\u0bcd\u0b95\u0bae\u0bcd! JanMitra AI-\u0b95\u0bcd\u0b95\u0bc1 \u0bb5\u0bb0\u0bb5\u0bc7\u0bb1\u0bcd\u0b95\u0bbf\u0bb1\u0bcb\u0bae\u0bcd. \u0b89\u0b99\u0bcd\u0b95\u0bb3\u0bcd \u0b95\u0bc7\u0bb3\u0bcd\u0bb5\u0bbf\u0baf\u0bc8 \u0b85\u0ba9\u0bc1\u0baa\u0bcd\u0baa\u0bc1\u0b99\u0bcd\u0b95\u0bb3\u0bcd.",\n'
    elif '"te": "\\u0c38' in line:    # corrupted Telugu welcome
        lines[i] = '            "te": "\u0c38\u0c4d\u0c35\u0c3e\u0c17\u0c24\u0c02! \u0c26\u0caf\u0c1a\u0c47\u0c38\u0c3f \u0c2e\u0c40 \u0c2a\u0c4d\u0c30\u0c36\u0c4d\u0c28\u0c28\u0c41 \u0c2a\u0c02\u0c2a\u0c02\u0c21\u0c3f.",\n'
    elif '"kn": "\\u0cb8' in line:    # wrong Kannada welcome
        lines[i] = '            "kn": "\u0cb8\u0ccd\u0cb5\u0cbe\u0c97\u0ca4! \u0ca6\u0caf\u0cb5\u0cbf\u0c9f\u0ccd\u0c9f\u0cc1 \u0ca8\u0cbf\u0cae\u0ccd\u0cae \u0caa\u0ccd\u0cb0\u0cb6\u0ccd\u0ca8\u0cc6\u0caf\u0ca8\u0ccd\u0ca8\u0cc1 \u0c95\u0cb3\u0cc1\u0cb9\u0cbf\u0cb8\u0cbf.",\n'

with io.open(path, "w", encoding="utf-8", newline="") as f:
    f.writelines(lines)

print("Patched. Verify region:")
with io.open(path, encoding="utf-8") as f:
    content = f.read()
start = content.find("_ACK_MESSAGES")
print(content[start:start+900])
