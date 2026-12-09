"""Rebuild clean circular alpha masks for the four scheme illustrations."""
import math
import os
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

    # Bounding box of the bright backdrop/artwork (ignores black surround).
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            if max(r, g, b) > 120:
                xs.append(x); ys.append(y)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2 + 2, (y1 - y0) / 2 + 2

    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
            if d <= 0.985:
                a = 255
            elif d >= 1.015:
                a = 0
            else:
                a = int(255 * (1.015 - d) / 0.03)
            px[x, y] = (r, g, b, a)

    im.save(os.path.join(DST, dst))

    # Preview on the matching card tint.
    tint = tints[dst]
    bg = Image.new("RGB", (w, h), tint)
    bg.paste(im, mask=im.getchannel("A"))
    bg.save(os.path.join(DST, "preview_" + dst.replace(".png", ".jpg")), quality=92)
    print(f"{dst}: circle center=({cx:.0f},{cy:.0f}) radii=({rx:.0f},{ry:.0f})")
