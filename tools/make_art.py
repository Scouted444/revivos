"""Generates RevivOS wallpapers and login background. Run: python3 tools/make_art.py"""
import math, random, os
from PIL import Image, ImageDraw, ImageFilter

OUT = "config/includes.chroot/usr/share/backgrounds/revivos"
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080

def gradient(c1, c2):
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        for x in range(0, W):
            t = (x / W * 0.35 + y / H * 0.65)
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return img

def soft(blobs, blur=28, k=8):
    """Draw blobs small, blur, then scale up = smooth big glows."""
    small = Image.new("RGB", (W // k, H // k))
    d = ImageDraw.Draw(small)
    for (x0, y0, x1, y1, col) in blobs:
        d.ellipse([x0 / k, y0 / k, x1 / k, y1 / k], fill=col)
    return small.filter(ImageFilter.GaussianBlur(blur)).resize((W, H), Image.BICUBIC)

def add(a, b):
    from PIL import ImageChops
    return ImageChops.add(a, b)

def ring(img, cx, cy, r, width, col, alpha):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # 300 degree arc + arrow + dot, like the logo
    d.arc([cx - r, cy - r, cx + r, cy + r], start=-90 + 40, end=-90 + 360 - 25, fill=col + (alpha,), width=width)
    d.ellipse([cx - r * .3, cy - r * .3, cx + r * .3, cy + r * .3], fill=col + (alpha,))
    a = math.radians(-90 + 360 - 25)
    ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
    s = width * 1.6
    d.polygon([(ex - s, ey + s * .2), (ex + s * .3, ey - s * .9), (ex + s * .6, ey + s * .8)], fill=col + (alpha,))
    base = img.convert("RGBA")
    base.alpha_composite(ov)
    return base.convert("RGB")

def stars(img, n, seed):
    random.seed(seed)
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y = random.randrange(W), random.randrange(int(H * .75))
        b = random.randint(70, 190)
        r = random.choice([0, 0, 0, 1])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(255, b + 30)))
    return img

def noise(img, amt=6, seed=1):
    """Fine film grain so gradients don't band on cheap screens."""
    n = Image.effect_noise((W, H), 18).convert("RGB")
    from PIL import ImageChops
    return Image.blend(img, ImageChops.overlay(img, n), 0.05)

# 1. Aurora (default)
img = gradient((14, 16, 28), (22, 26, 44))
img = add(img, Image.new("RGB", (W, H)))
img = add(img, soft([(-300, 600, 1000, 1300, (16, 90, 72)), (1000, -300, 2300, 500, (52, 34, 100)),
                     (1300, 650, 2200, 1350, (14, 60, 90)), (600, 250, 1300, 700, (10, 40, 50))]))
img = stars(img, 260, 3)
img = ring(img, 1560, 700, 230, 30, (79, 209, 165), 38)
noise(img).save(f"{OUT}/01-aurora.jpg", quality=90)
img.save(f"{OUT}/wallpaper.jpg", quality=90)

# 2. Dusk
img = gradient((30, 16, 46), (70, 26, 50))
img = add(img, soft([(400, 750, 1500, 1500, (120, 52, 30)), (-400, -300, 800, 500, (56, 24, 90))]))
img = stars(img, 180, 7)
img = ring(img, 960, 540, 170, 22, (255, 190, 150), 30)
noise(img, seed=2).save(f"{OUT}/02-dusk.jpg", quality=90)

# 3. Retro grid
img = gradient((10, 8, 24), (34, 14, 52))
d = ImageDraw.Draw(img)
hz = int(H * .58)
for i in range(0, 40):  # horizontal lines with perspective
    y = hz + int((i / 40) ** 2.2 * (H - hz))
    d.line([(0, y), (W, y)], fill=(200, 60, 200), width=1)
for i in range(-30, 31):
    d.line([(W / 2 + i * 18, hz), (W / 2 + i * 160, H)], fill=(200, 60, 200), width=1)
img = add(img, soft([(W / 2 - 500, hz - 520, W / 2 + 500, hz + 200, (90, 30, 60))], blur=20))
sun = Image.new("RGB", (W, H)); ds = ImageDraw.Draw(sun)
for i in range(260, 0, -2):  # vertical gradient sun, yellow->pink
    t = i / 260
    col = (255, int(220 - 140 * (1 - t) * 0 - 120 * (1 - t)), int(120 + 60 * (1 - t)))
for yy in range(hz - 300, hz):
    t = (yy - (hz - 300)) / 300
    half = int(math.sqrt(max(0, 260 ** 2 - (yy - (hz - 40)) ** 2)))
    if (yy // 14) % 4 == 3 and t > 0.45:
        continue  # classic sun stripes
    ds.line([(W / 2 - half, yy), (W / 2 + half, yy)], fill=(255, int(210 - 130 * t), int(90 + 80 * t)))
img = add(img, sun)
d = ImageDraw.Draw(img)
d.rectangle([0, hz, W, hz + 2], fill=(255, 140, 220))
img = stars(img, 140, 11)
noise(img, seed=3).save(f"{OUT}/03-retro.jpg", quality=90)

# 4. Plain slate (lightest on old GPUs)
img = gradient((24, 27, 40), (30, 34, 50))
img = ring(img, W // 2, H // 2, 150, 20, (79, 209, 165), 26)
img.save(f"{OUT}/04-slate.jpg", quality=92)

# 5. Classic - flat teal, the stock Windows 98/2000 desktop color.
# Deliberately plain: no gradient, no glow, cheapest possible to draw.
img = Image.new("RGB", (W, H), (0, 128, 128))
img = noise(img, amt=4, seed=5)
img.save(f"{OUT}/05-classic.jpg", quality=85)

# 6. Aero - glassy blue "ribbon" in the spirit of the Windows 7 default:
# a deep-to-light vertical blue with bright diagonal glass streaks and a
# soft glow pooling in the lower right, like light through frosted glass.
def vgrad(c1, c2):
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / H
        row = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = row
    return img

img = vgrad((8, 40, 110), (120, 195, 245))
img = add(img, soft([(900, 500, 2400, 1400, (120, 170, 255)),
                     (-300, 650, 900, 1250, (60, 130, 230))], blur=90))
band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
db = ImageDraw.Draw(band)
for i in range(5):
    x0 = -400 + i * 460
    # wide soft streak
    db.polygon([(x0, H), (x0 + 260, H), (x0 + 760, 0), (x0 + 500, 0)],
              fill=(255, 255, 255, 30))
    # thin bright highlight along its leading edge - the "glass" line
    db.polygon([(x0 + 240, H), (x0 + 270, H), (x0 + 770, 0), (x0 + 740, 0)],
              fill=(255, 255, 255, 90))
img = img.convert("RGBA")
img.alpha_composite(band.filter(ImageFilter.GaussianBlur(2)))
img = img.convert("RGB")
noise(img, seed=6).save(f"{OUT}/06-aero.jpg", quality=92)

print("done")
