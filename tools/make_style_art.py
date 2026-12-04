"""Art for the Seven and Classic desktop styles (all original drawings).
Run from repo root: python3 tools/make_style_art.py"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

ST = "config/includes.chroot/usr/share/revivos/styles"
BG = "config/includes.chroot/usr/share/backgrounds/revivos"
W, H = 1920, 1080

def soft(blobs, size=(W, H), blur=28, k=8):
    w, h = size
    s = Image.new("RGB", (w // k, h // k)); d = ImageDraw.Draw(s)
    for (x0, y0, x1, y1, c) in blobs:
        d.ellipse([x0 / k, y0 / k, x1 / k, y1 / k], fill=c)
    return s.filter(ImageFilter.GaussianBlur(blur)).resize(size, Image.BICUBIC)

# ---------- Seven wallpaper: deep blue with light beams and a glowing ring ----------
img = Image.new("RGB", (W, H))
px = img.load()
for y in range(H):
    for x in range(W):
        dx, dy = (x - W * .5) / W, (y - H * .45) / H
        r = math.sqrt(dx * dx + dy * dy)
        t = min(1, r * 1.6)
        px[x, y] = (int(30 - 22 * t), int(110 - 80 * t), int(200 - 120 * t))
img = ImageChops.add(img, soft([(500, 150, 1400, 900, (20, 70, 90)), (-300, 700, 700, 1400, (0, 40, 60)),
                                (1300, -200, 2300, 500, (10, 50, 90))]))
beams = Image.new("RGB", (W // 4, H // 4)); d = ImageDraw.Draw(beams)
for i, (ang, w, c) in enumerate([(-28, 26, (70, 140, 200)), (-14, 14, (90, 160, 210)), (6, 40, (40, 110, 180)),
                                 (22, 18, (80, 150, 210)), (38, 30, (40, 100, 170))]):
    cx, cy = W / 8, H / 4 * 1.2
    a = math.radians(-90 + ang)
    ex, ey = cx + math.cos(a) * 600, cy + math.sin(a) * 600
    nx, ny = -math.sin(a) * w / 2, math.cos(a) * w / 2
    d.polygon([(cx, cy), (ex + nx, ey + ny), (ex - nx, ey - ny)], fill=c)
beams = beams.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BICUBIC)
img = Image.blend(img, ImageChops.add(img, beams), 0.55)
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
cx, cy, r = W // 2, int(H * .45), 170
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
gd.ellipse([cx - r - 60, cy - r - 60, cx + r + 60, cy + r + 60], fill=(120, 220, 255, 70))
glow = glow.filter(ImageFilter.GaussianBlur(60))
od.arc([cx - r, cy - r, cx + r, cy + r], -50, 245, fill=(220, 245, 255, 235), width=26)
od.ellipse([cx - 48, cy - 48, cx + 48, cy + 48], fill=(220, 245, 255, 235))
a = math.radians(245); ex, ey = cx + r * math.cos(a), cy + r * math.sin(a); s = 42
od.polygon([(ex - s, ey + s * .2), (ex + s * .3, ey - s * .9), (ex + s * .6, ey + s * .8)], fill=(220, 245, 255, 235))
base = img.convert("RGBA"); base.alpha_composite(glow); base.alpha_composite(ov)
img = base.convert("RGB")
img = Image.blend(img, ImageChops.overlay(img, Image.effect_noise((W, H), 16).convert("RGB")), 0.04)
img.save(f"{BG}/05-seven.jpg", quality=90)
seven_wall = img

# ---------- Classic wallpaper: plain teal ----------
classic_wall = Image.new("RGB", (W, H), (0, 128, 128))
classic_wall.save(f"{BG}/06-classic.png", optimize=True)

# ---------- Seven start orb (original: glossy sphere with the RevivOS ring) ----------
def orb(size=128, hover=False):
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).ellipse([8, 8, S - 8, S - 8], fill=255)
    g = Image.new("RGB", (S, S)); gp = ImageDraw.Draw(g)
    for y in range(S):
        t = y / S
        c = (int(40 + 40 * (1 - t)), int(120 + 60 * (1 - t)), int(200 + 40 * (1 - t))) if not hover else \
            (int(60 + 50 * (1 - t)), int(160 + 60 * (1 - t)), int(230 + 25 * (1 - t)))
        gp.line([(0, y), (S, y)], fill=c)
    im.paste(g, (0, 0), m)
    rim = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(rim).ellipse([8, 8, S - 8, S - 8], outline=(10, 40, 80, 255), width=10)
    im.alpha_composite(rim)
    sym = Image.new("RGBA", (S, S), (0, 0, 0, 0)); sd = ImageDraw.Draw(sym)
    c, r = S / 2, S * .27
    sd.arc([c - r, c - r, c + r, c + r], -50, 245, fill=(255, 255, 255, 255), width=int(S * .075))
    sd.ellipse([c - S * .07, c - S * .07, c + S * .07, c + S * .07], fill=(255, 255, 255, 255))
    a = math.radians(245); ex, ey = c + r * math.cos(a), c + r * math.sin(a); s = S * .1
    sd.polygon([(ex - s, ey + s * .2), (ex + s * .3, ey - s * .9), (ex + s * .6, ey + s * .8)], fill=(255, 255, 255, 255))
    im.alpha_composite(sym)
    gl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse([S * .14, S * .06, S * .86, S * .52], fill=(255, 255, 255, 95))
    gl = gl.filter(ImageFilter.GaussianBlur(S * .02))
    clip = Image.new("L", (S, S), 0); ImageDraw.Draw(clip).ellipse([8, 8, S - 8, S - 8], fill=255)
    gl.putalpha(ImageChops.multiply(gl.getchannel("A"), clip))
    im.alpha_composite(gl)
    return im.resize((size, size), Image.LANCZOS)

orb(64).save(f"{ST}/seven/orb.png"); orb(64, True).save(f"{ST}/seven/orb-hover.png")

# ---------- Classic start button logo (small four-colour ring) ----------
im = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for i, col in enumerate([(220, 40, 30), (40, 160, 40), (30, 70, 200), (240, 190, 0)]):
    d.pieslice([6, 6, 58, 58], -90 + i * 90 + 8, -90 + (i + 1) * 90 - 8, fill=col)
d.ellipse([20, 20, 44, 44], fill=(0, 0, 0, 0))
im2 = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); im2.paste(im, (0, 0), im)
ImageDraw.Draw(im2).ellipse([20, 20, 44, 44], fill=(0, 0, 0, 0))
im.save(f"{ST}/classic/start.png")

# ---------- Preview thumbnails for the style picker ----------
def preview(wall, kind):
    pw, ph = 320, 180
    p = wall.resize((pw, ph), Image.LANCZOS).convert("RGB"); d = ImageDraw.Draw(p)
    if kind == "revivos":
        d.rectangle([0, ph - 16, pw, ph], fill=(22, 25, 37))
        d.rounded_rectangle([4, ph - 13, 40, ph - 3], 2, fill=(79, 209, 165))
        d.rounded_rectangle([46, ph - 13, 100, ph - 3], 2, fill=(45, 50, 70))
        d.rectangle([70, 26, 250, 130], fill=(22, 25, 37)); d.rectangle([70, 26, 250, 36], fill=(30, 34, 51))
        d.rectangle([70, 36, 110, 130], fill=(16, 19, 28))
    elif kind == "seven":
        d.rectangle([0, ph - 18, pw, ph], fill=(30, 55, 85))
        d.line([(0, ph - 18), (pw, ph - 18)], fill=(120, 160, 200))
        p.paste(orb(16), (4, ph - 17), orb(16))
        for i in range(3):
            d.rounded_rectangle([26 + i * 22, ph - 16, 44 + i * 22, ph - 2], 2, fill=(70, 110, 150))
        d.rectangle([70, 26, 250, 130], fill=(250, 250, 252), outline=(90, 120, 160))
        d.rectangle([70, 26, 250, 38], fill=(170, 200, 230))
        d.rectangle([236, 28, 248, 36], fill=(200, 60, 50))
    else:
        d.rectangle([0, ph - 16, pw, ph], fill=(192, 192, 192)); d.line([(0, ph - 16), (pw, ph - 16)], fill=(255, 255, 255))
        d.rectangle([3, ph - 13, 40, ph - 3], fill=(192, 192, 192), outline=(64, 64, 64))
        d.rectangle([70, 26, 250, 130], fill=(192, 192, 192), outline=(64, 64, 64))
        for x in range(180):
            t = x / 180
            d.line([(71 + x, 28), (71 + x, 37)], fill=(int(0 + 16 * t), int(0 + 132 * t), int(128 + 80 * t)))
        d.rectangle([76, 44, 244, 124], fill=(255, 255, 255), outline=(128, 128, 128))
    return p

revivos_wall = Image.open(f"{BG}/01-aurora.jpg")
for k, w in (("revivos", revivos_wall), ("seven", seven_wall), ("classic", classic_wall)):
    if not os.path.exists(f"{ST}/{k}/preview.png"):  # real screenshots from the boot test win
        preview(w, k).save(f"{ST}/{k}/preview.png")
print("ok")
