"""Clean background: flood-fill black from borders, then soften gray fringes."""
import os
from collections import deque
from PIL import Image

SRC = r"C:\Users\Muskan\Desktop"
DST = r"C:\Users\Muskan\Documents\whatsapp-grievance-bot\frontend\public\images"
mapping = {
    "1.png": "pm-kisan.png",
    "2.png": "pm-jay.png",
    "3.png": "pm-ujjwala.png",
    "4.png": "pmay-g.png",
}
tints = {
    "pm-kisan.png": (231, 244, 234),
    "pm-jay.png": (230, 241, 251),
    "pm-ujjwala.png": (251, 234, 221),
    "pmay-g.png": (239, 233, 251),
}

for src, dst in mapping.items():
    im = Image.open(os.path.join(SRC, src)).convert("RGBA")
    w, h = im.size
    px = im.load()

    visited = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if max(r, g, b) <= 45:
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, _ = px[x, y]
            if max(r, g, b) <= 45:
                q.append((x, y))

    while q:
        x, y = q.popleft()
        idx = y * w + x
        if visited[idx]:
            continue
        visited[idx] = 1
        r, g, b, _ = px[x, y]
        if max(r, g, b) > 45:
            continue
        px[x, y] = (r, g, b, 0)
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny * w + nx]:
                q.append((nx, ny))

    # Remove dark gray anti-alias fringe next to the transparent region.
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            idx = y * w + x
            if visited[idx]:
                continue
            r, g, b, a = px[x, y]
            if a != 255:
                continue
            lum = max(r, g, b)
            if lum > 190 or (lum - min(r, g, b)) > 28:
                continue
            if any(px[nx, ny][3] == 0 for nx, ny in
                   ((x+1,y), (x-1,y), (x,y+1), (x,y-1))):
                if lum <= 60:
                    px[x, y] = (r, g, b, 0)
                else:
                    px[x, y] = (r, g, b, int((lum - 60) * 255 / 130))

    im.save(os.path.join(DST, dst))
    tint = tints[dst]
    bg = Image.new("RGB", (w, h), tint)
    bg.paste(im, mask=im.getchannel("A"))
    bg.save(os.path.join(DST, "preview_" + dst.replace(".png", ".jpg")), quality=92)
    print("cleaned", dst)
