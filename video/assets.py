"""Cuts the four source pictures (video/src) into the trailer's layers (video/a): assets.py"""
import os
import cv2
import numpy as np
from PIL import Image
V = os.path.dirname(os.path.abspath(__file__)); src = lambda n: np.array(Image.open(f"{V}/src/{n}").convert("RGB")); out = lambda n: f"{V}/a/{n}"
os.makedirs(f"{V}/a", exist_ok=True)
step = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
def save(rgb, a, n, box=None):
    im = Image.fromarray(np.dstack([rgb, (a * 255).astype(np.uint8)]), "RGBA"); (im.crop(box) if box else im).save(out(n)); return im
def biggest(m, keep=1):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); ids = 1 + np.argsort(st[1:, 4])[::-1][:keep]; return np.isin(lab, ids)
def cut(im, sure, never, it=6):
    """GrabCut from polygons that are surely the man / surely the backdrop, edge softened over two pixels."""
    m = np.full(im.shape[:2], cv2.GC_PR_FGD, np.uint8); cv2.fillPoly(m, [np.array(p) for p in never], cv2.GC_BGD); cv2.fillPoly(m, [np.array(p) for p in sure], cv2.GC_FGD)
    cv2.grabCut(im[..., ::-1].copy(), m, None, np.zeros((1, 65)), np.zeros((1, 65)), it, cv2.GC_INIT_WITH_MASK)
    f = biggest((m == 1) | (m == 3)); f = ~biggest(~f, 3) if (~f).any() else f
    return step(cv2.GaussianBlur(cv2.erode(f.astype(np.float32), np.ones((3, 3))), (0, 0), 1.3), .25, .85)

# The portrait: bust alone, without its painted sparkle (the trailer draws its own), eye open -> closed for the wink.
p = src("freddy.webp"); h, w = p.shape[:2]
star = np.zeros((h, w), np.uint8)
for a, b, t in [((724, 592), (724, 708), 9), ((686, 643), (780, 643), 7), ((700, 667), (762, 608), 6), ((700, 618), (754, 672), 6)]: cv2.line(star, a, b, 255, t)
cv2.circle(star, (724, 643), 13, 255, -1)
p = cv2.inpaint(p, star, 5, cv2.INPAINT_TELEA)
sure = [[(420, 150), (850, 130), (850, 600), (700, 790), (420, 700), (330, 450)], [(310, 740), (680, 900), (1000, 1373), (30, 1373), (40, 980), (240, 860)]]
never = [[(0, 0), (w, 0), (w, 1000), (900, 940), (840, 700), (960, 330), (900, 60), (640, 8), (480, 30), (330, 160), (270, 340), (270, 620), (180, 760), (0, 830)]]
a = cut(p, sure, never); bust = save(p, a, "freddy.png")
def lid(im, u, cx=608, cy=399, rx=56, up=22, dn=13):
    """Pulls the skin above the eye down over it, the lash line ending on the lower lid."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); s = np.clip(1 - ((xx - cx) / rx) ** 2, 0, 1) ** .5; tilt = (xx - cx) * .17
    y = yy - cy - tilt; top = -up * s * .75; low = dn * s; edge = top + (low - top) * u
    sy = np.where(y < edge, -46 + (y + 46) * (top + 46) / np.maximum(edge + 46, 1), np.where(y < low, y, y))
    my = np.where((y > -46) & (y < edge) & (s > 0), sy + cy + tilt, yy)
    return cv2.remap(im, xx, my.astype(np.float32), cv2.INTER_CUBIC)
box = (500, 330, 720, 450)
for i, u in enumerate((.35, .7, 1)): Image.fromarray(lid(p, u)).crop(box).save(out(f"lid{i}.png"))

# The mouth, cut-out style: everything under the upper teeth slides down with the jaw, dark behind it.
teeth = np.interp(np.arange(w), [553, 575, 600, 640, 680, 715, 745, 768], [588, 608, 631, 644, 655, 660, 652, 634]).astype(np.float32)
def jaw(im, al, d):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); s = np.clip(1 - ((xx - 660) / 108) ** 2, 0, 1) ** .6; near = np.clip(1 - np.maximum(np.abs(xx - 650) - 95, 0) / 110, 0, 1); near = near * near * (3 - 2 * near)
    t = teeth[None, :]; low = yy - t; fall = np.clip(1 - np.maximum(low - 150, 0) / 260, 0, 1); fall = fall * fall * (3 - 2 * fall)
    open_ = d * np.where(np.abs(xx - 660) < 108, s, 0); shift = d * near * fall; shift = np.where(low < 60, open_ + (shift - open_) * np.clip(low / 60, 0, 1), shift)
    my = np.where(low > 0, yy - shift, yy); r4 = np.dstack([im, (al * 255).astype(np.uint8)]); r4 = cv2.remap(r4, xx, my.astype(np.float32), cv2.INTER_CUBIC)
    gap = step(low, 0, 2) * step(open_ - low, 0, 2); depth = np.clip(low / np.maximum(open_, 1), 0, 1)[..., None]
    r4[..., :3] = (r4[..., :3] * (1 - gap[..., None]) + (np.array([38, 8, 8]) * (1 - depth) + np.array([128, 38, 34]) * depth) * gap[..., None]).astype(np.uint8); return r4
for i, d in enumerate((10, 20, 32)): Image.fromarray(jaw(p, a, d), "RGBA").crop((440, 560, 880, 1100)).save(out(f"bouche{i}.png"))

# The banner: plate, lettering, man, rabbit.
b = src("lapin.webp"); H, W = b.shape[:2]; f = b.astype(float); R, G, B = f[..., 0], f[..., 1], f[..., 2]
yy, xx = np.mgrid[0:H, 0:W]
man = cut(b, [[(230, 120), (480, 110), (480, 330), (440, 390), (380, 480), (230, 330)], [(130, 420), (330, 600), (430, 600), (400, 735), (20, 735), (20, 540)], [(470, 600), (600, 545), (735, 520), (650, 555), (620, 600), (560, 700), (420, 735)]],
          [[(12, 12), (W, 12), (W, H), (690, H), (700, 580), (800, 540), (790, 495), (640, 495), (520, 590), (440, 520), (500, 420), (560, 240), (560, 90), (420, 30), (250, 36), (165, 120), (150, 330), (90, 390), (12, 470)], [(672, 562), (750, 550), (700, 620), (686, 600)], [(490, 345), (486, 425), (448, 432), (470, 385)]])
man[:, :11] = 0; man[728:] = 0
save(b, man, "doigt.png", (0, 0, 820, H))
warm = step(R, 45, 120) * step(R / np.maximum(G, 1), .84, .95)
zone = lambda x0, y0, x1, y1: (xx > x0) & (xx < x1) & (yy > y0) & (yy < y1)
rab = warm * (zone(1340, 215, 1940, 680)) ; core = cv2.dilate(biggest(rab > .5).astype(np.uint8), np.ones((9, 9))); solid = cv2.morphologyEx((rab > .5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15))) * core
solid[380:430, 1830:1880] = 1; inner = cv2.erode(solid, np.ones((7, 7))); ra = np.maximum(rab * core, cv2.GaussianBlur(inner.astype(np.float32), (0, 0), 2))
txt = warm * zone(600, 40, 1540, 640) * (man < .05) * (1 - zone(1335, 395, 1540, 640))
save(b, txt, "titre.png")
hole = ((cv2.dilate(np.maximum(np.maximum(man, txt), ra * 1.).astype(np.float32), np.ones((25, 25))) > .05) & zone(14, 14, W - 14, H - 12)) | zone(1000, 600, 1960, 700) | zone(600, 40, 1540, 640)
small = cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA); sh = cv2.resize(hole.astype(np.uint8), (W // 4, H // 4), interpolation=cv2.INTER_NEAREST)
fill = cv2.resize(cv2.GaussianBlur(cv2.inpaint(small, cv2.dilate(sh, np.ones((3, 3))), 6, cv2.INPAINT_TELEA), (0, 0), 6), (W, H), interpolation=cv2.INTER_CUBIC).astype(float)
fill += np.random.default_rng(3).normal(0, 1.6, (H, W, 1)); k = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 3)[..., None]
plate = f * (1 - k) + fill * k; plate[:, :W // 2] = plate[:, ::-1][:, :W // 2]          # the right half, clean of the man, stands for both
Image.fromarray(plate.clip(0, 255).astype(np.uint8)).save(out("plaque.png"))

# The rabbit's gallop: one painted pose bent into eight. Legs turn around hip and shoulder, the back arches.
x0, y0, x1, y1 = 1300, 180, 1980, 720; r = b[y0:y1, x0:x1]; ra = ra[y0:y1, x0:x1].astype(np.float32)
# Fur edges keep the plate's green: take the colour from just inside.
near = cv2.inpaint(r, ((ra < .9) & (ra > 0)).astype(np.uint8), 4, cv2.INPAINT_TELEA); r = np.where(ra[..., None] > .9, r, near)
prem = np.dstack([r.astype(np.float32) * ra[..., None], ra * 255]); hh, ww = ra.shape; Y, X = np.mgrid[0:hh, 0:ww].astype(np.float32)
soft = lambda v, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((v - a) / (b - a), 0, 1))
sheet = []
for i in range(8):
    q = 2 * np.pi * i / 8; g = .5 - .5 * np.cos(q)            # 0: stretched as painted, 1: gathered under the body
    dx, dy = np.zeros_like(X), np.zeros_like(X)
    for (cx, cy), ang, side, wgt in [((205, 330), 52 * g, -1, soft(Y + (X - 205) * .35, 335, 400) * (1 - soft(X, 270, 350))), ((490, 330), 50 * g, 1, soft(Y, 335, 385) * soft(X, 390, 470))]:
        t = np.deg2rad(ang * side) * wgt; c, s = np.cos(t), np.sin(t); u, v = X - cx, Y - cy; dx += c * u + s * v - u; dy += -s * u + c * v - v
    arch = -26 * g * np.exp(-((X - 340) / 120) ** 2); dy -= arch * soft(Y, 100, 200)
    fr = cv2.remap(prem, (X + dx).astype(np.float32), (Y + dy).astype(np.float32), cv2.INTER_CUBIC, borderValue=0); sheet.append(fr * biggest(fr[..., 3] > 20)[..., None])
s = np.concatenate(sheet, 1).clip(0, 255); al = s[..., 3:]; Image.fromarray(np.dstack([(s[..., :3] * 255 / np.maximum(al, 1)).clip(0, 255), al[..., 0]]).astype(np.uint8), "RGBA").save(out("course.png"))

Image.open(f"{V}/src/porte.webp").convert("RGB").save(out("porte.jpg"), quality=95)
Image.open(f"{V}/src/fatigue.jpg").convert("RGB").crop((14, 4, 708, 572)).resize((1388, 1136), Image.LANCZOS).save(out("fatigue.jpg"), quality=94)
n = np.random.default_rng(7).normal(128, 44, (540, 960)).clip(0, 255).astype(np.uint8); Image.fromarray(n, "L").save(out("grain.png"))
