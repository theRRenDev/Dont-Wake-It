# Makes the low-resolution prop textures. Run: python make_textures.py
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "Textures"
FONTS = Path("C:/Windows/Fonts")
rng = np.random.default_rng(7)

def noise(h, w, cells):
    """Tileable smooth noise in 0..1."""
    g = rng.random((cells, cells))
    y, x = np.arange(h) * cells / h, np.arange(w) * cells / w
    y0, x0 = y.astype(int), x.astype(int)
    fy, fx = (y - y0)[:, None], (x - x0)[None, :]
    a, b = g[y0][:, x0], g[y0][:, (x0 + 1) % cells]
    c, d = g[(y0 + 1) % cells][:, x0], g[(y0 + 1) % cells][:, (x0 + 1) % cells]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

def fractal(h, w):
    n = sum(noise(h, w, c) * k for c, k in ((4, .4), (8, .3), (16, .2), (32, .1)))
    return (n - n.min()) / (n.max() - n.min())

def surface(size, base, spread, spots=None, amount=0.0, grain=.1):
    h, w = size
    v = 1 + (fractal(h, w) - .5) * spread + (rng.random((h, w)) - .5) * grain
    img = np.array(base, float)[None, None] * v[..., None]
    if spots is not None:
        m = fractal(h, w) * .8 + rng.random((h, w)) * .2
        cut = np.quantile(m, 1 - amount)
        k = np.clip((m - cut) / (1 - cut) * 3, 0, 1)[..., None] * .85
        img = img * (1 - k) + np.array(spots, float) * (.7 + .5 * rng.random((h, w, 1))) * k
    return np.clip(img, 0, 255)

def save(img, name, step=8):
    a = np.asarray(img, float)
    Image.fromarray((np.round(a / step) * step).clip(0, 255).astype("uint8")).save(OUT / f"tex_{name}_albedo.png")

RUST = (112, 58, 26)
save(surface((128, 128), (62, 62, 60), .7, RUST, .22), "metal_dark")
save(surface((128, 128), (128, 126, 114), .5, RUST, .14), "metal_enamel")
save(surface((128, 128), (92, 98, 84), .6, (70, 44, 26), .06), "concrete")
save(surface((64, 64), (150, 118, 58), .6, (70, 50, 24), .15), "brass")
save(surface((128, 128), (214, 200, 166), .22, (132, 78, 34), .07), "egg_shell")
save(surface((32, 32), (168, 34, 28), .3, (70, 24, 18), .08), "button_red")
save(surface((32, 32), (206, 152, 30), .3, (90, 58, 18), .08), "button_yellow")
save(surface((32, 32), (44, 84, 160), .3, (24, 34, 60), .08), "button_blue")
save(surface((32, 32), (182, 150, 78), .25), "tape")

wood = surface((64, 64), (104, 58, 30), .3)
wood *= (.8 + .35 * np.repeat(noise(64, 64, 16)[:, :1], 64, 1))[..., None]
wood[::16] *= .55
save(wood, "wood")

def lettered(size, base, lines, font, name, ink=(30, 26, 22)):
    """lines: (text, x or None for centred, baseline-centre y, font size)"""
    w, h = size
    img = Image.fromarray(surface((h, w), base, .3, RUST, .08).astype("uint8"))
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    for text, x, y, px in lines:
        f = ImageFont.truetype(str(FONTS / font), px)
        d.text((w / 2 if x is None else x, y), text, ink, f, anchor="mm" if x is None else "lm")
    return img

for word in ("HEAT", "MUSIC", "COOL"):
    save(lettered((96, 32), (176, 166, 136), [(word, None, 16, 25)], "bahnschrift.ttf", word), f"label_{word.lower()}")
save(lettered((160, 72), (206, 194, 158), [("BEGIN", None, 21, 29), ("EXPERIMENT", None, 51, 24)],
              "bahnschrift.ttf", "begin"), "button_begin")

note = lettered((512, 352), (204, 184, 140), [], "bahnschrift.ttf", "note")
d = ImageDraw.Draw(note)
for i in range(5):
    d.line([(0, 118 + i * 54), (512, 118 + i * 54)], (150, 148, 130), 2)
d.line([(0, 64), (512, 64)], (170, 70, 54), 3)
d.fontmode = "1"
for i, (t, px) in enumerate((("SPECIMEN 07 - CARE", 42), ("Shivering? Apply heat.", 40), ("Steam? Activate cooling.", 40),
        ("Restless? Play the music box.", 36), ("Stop when symptoms disappear.", 34), ("Don't let it hatch.", 40))):
    f = ImageFont.truetype(str(FONTS / "segoeprb.ttf"), px)
    while f.getlength(t) > 476:
        px -= 1
        f = ImageFont.truetype(str(FONTS / "segoeprb.ttf"), px)
    d.text((18, 34 + i * 55), t, (34, 28, 24), f, anchor="lm")
save(note, "note")

# Self-check: every file exists, and tileable textures have no visible seam.
files = sorted(OUT.glob("tex_*.png"))
assert len(files) == 15, len(files)
for n in ("metal_dark", "metal_enamel", "concrete", "egg_shell"):
    a = np.asarray(Image.open(OUT / f"tex_{n}_albedo.png"), float)
    seam, inner = abs(a[:, 0] - a[:, -1]).mean(), abs(a[:, 1:] - a[:, :-1]).mean()
    assert seam < inner * 2, (n, seam, inner)
sheet = Image.new("RGB", (1060, 720))
x = y = 0
for f in files:
    im = Image.open(f)
    if im.width < 400: im = im.resize((200, 200 * im.height // im.width), 0)
    if x + im.width > 1060: x, y = 0, y + 205
    sheet.paste(im, (x, y)); x += im.width + 8
sheet.save(OUT.parent / "Previews" / "textures.png")
print("ok", len(files))
