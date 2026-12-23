"""Rounds the README's pictures and saves them for the web: readme.py  (after: node render.mjs readme a/readme)"""
import os
from PIL import Image, ImageDraw
V = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(V, "..", "docs", "img")
def save(im, name, size, play=False):
    im = im.convert("RGB").resize(size, Image.LANCZOS).convert("RGBA"); w, h = size; k = 4
    if play:
        d = Image.new("RGBA", (w * 2, h * 2)); g = ImageDraw.Draw(d); x = y = 1400; g.ellipse((x - 190, y - 190, x + 190, y + 190), fill=(209, 59, 41, 255), outline=(245, 232, 200, 255), width=18); g.polygon([(x - 62, y - 96), (x - 62, y + 96), (x + 104, y)], fill=(245, 232, 200, 255)); im.alpha_composite(d.resize(size, Image.LANCZOS))
    m = Image.new("L", (w * k, h * k)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * k - 1, h * k - 1), 36 * k, fill=255); im.putalpha(m.resize(size, Image.LANCZOS)); im.save(f"{out}/{name}.webp", quality=88, method=6)
for n in ("hero", "message", "rotation", "publie", "simulation", "echec", "video"):
    im = Image.open(f"{V}/a/readme/{n}.jpg"); save(im.crop((0, 14, 1920, 926)) if n == "hero" else im, n, (1600, 760) if n == "hero" else (1600, 900), n == "video")
Image.open(f"{V}/src/lapin.webp").convert("RGB").save(f"{out}/lapin.webp", quality=88, method=6)
