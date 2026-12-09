"""Remove opaque black backgrounds from the four Desktop illustrations."""
import os
from collections import deque
from PIL import Image

SRC = r"C:\Users\Muskan\Desktop"
DST = r"C:\Users\Muskan\Documents\whatsapp-grievance-bot\frontend\public\images"
os.makedirs(DST, exist_ok=True)

mapping = {
    "1.png": "pm-kisan.png",
    "2.png": "pm-jay.png",
    "3.png": "pm-ujjwala.png",
    "4.png": "pmay-g.png",
}

for src, dst in mapping.items():
    im = Image.open(os.path.join(SRC, src)).convert("RGBA")
    w, h = im.size
    px = im.load()

    # Flood-fill near-black pixels from the border only, so dark details
    # inside the artwork (hair, moustache, door, outlines) are preserved.
    visited = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if max(r, g, b) <= 32:
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, _ = px[x, y]
            if max(r, g, b) <= 32:
                q.append((x, y))

    while q:
        x, y = q.popleft()
        idx = y * w + x
        if visited[idx]:
            continue
        visited[idx] = 1
        r, g, b, _ = px[x, y]
        if max(r, g, b) > 32:
            continue
        px[x, y] = (r, g, b, 0)
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny * w + nx]:
                q.append((nx, ny))

    # Soften the anti-aliased fringe next to the removed background.
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            idx = y * w + x
            if visited[idx]:
                continue
            r, g, b, a = px[x, y]
            if a != 255:
                continue
            if max(r, g, b) > 90:
                continue
            near_transparent = any(
                px[nx, ny][3] == 0
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
            )
            if near_transparent:
                lum = max(r, g, b)
                alpha = max(0, min(255, int((lum - 32) * 255 / 58)))
                px[x, y] = (r, g, b, alpha)

    im.save(os.path.join(DST, dst))
    print(f"{src} -> {dst} ({w}x{h})")
