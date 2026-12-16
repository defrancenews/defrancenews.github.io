import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

IN = os.environ.get("RIN", "in"); OUT = os.environ.get("OUT", "out"); os.makedirs(OUT, exist_ok=True)
CFG = json.load(open(os.environ.get("CFG", IN + "/carousel.json")))
FONT = os.environ.get("FONT", os.path.join(os.path.dirname(__file__), "inter.ttf"))
WD, HT = 1080, 1350
NAVY = (20, 33, 61); CREAM = (244, 239, 230); ORANGE = (217, 83, 46); SAGE = (138, 154, 123)
MUTE = (110, 118, 135)
# Palettes par format : news (par défaut), ville (jumelages), culture
THEMES = {
    "ville":   {"NAVY": (74, 58, 34),  "CREAM": (247, 239, 224), "ORANGE": (190, 140, 52), "SAGE": (217, 83, 46)},
    "culture": {"NAVY": (66, 82, 62),  "CREAM": (244, 239, 230), "ORANGE": (214, 108, 72), "SAGE": (201, 162, 75)},
}
_t = THEMES.get(CFG.get("theme", ""), {})
NAVY = _t.get("NAVY", NAVY); CREAM = _t.get("CREAM", CREAM); ORANGE = _t.get("ORANGE", ORANGE); SAGE = _t.get("SAGE", SAGE)
WEIGHTS = {"thin": 200, "light": 300, "regular": 400, "medium": 500, "semibold": 600, "bold": 700, "extrabold": 800, "black": 900}
_fc = {}
def font(w, s):
    if (w, s) in _fc: return _fc[(w, s)]
    f = ImageFont.truetype(FONT, s); vals = []
    for a in f.get_variation_axes():
        vals.append((32 if s >= 40 else 14) if a["maximum"] <= 100 else WEIGHTS[w])
    f.set_variation_by_axes(vals)
    _fc[(w, s)] = f; return f

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    return lines

def title_lines(t):
    if isinstance(t, list): return t
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    for size in (112, 100, 90):
        ls = wrap(d, t, font("black", size), WD - 128)
        if len(ls) <= 4: break
    out = []
    for k, l in enumerate(ls):
        out.append([l, "b" if (k % 2 == 0 or k == len(ls) - 1) else "t"])
    return out, size

def tracked(d, xy, text, f, fill, sp=6):
    x, y = xy
    for c in text:
        d.text((x, y), c, font=f, fill=fill); x += d.textlength(c, font=f) + sp
    return x - xy[0]

def wordmark(d, x, y, size, color):
    f = font("black", size); tr = -0.06 * size
    for ch in "defrance":
        d.text((x, y), ch, font=f, fill=color); x += d.textlength(ch, font=f) + tr
    d.text((x, y), ".", font=f, fill=ORANGE)

def chrome(d, i, n, color, rubric=None, logo=None):
    wordmark(d, 64, 56, 30, logo or color)
    if rubric:
        f = font("semibold", 20)
        w = sum(d.textlength(c, font=f) + 6 for c in rubric) - 6
        tracked(d, (WD - 64 - w, 64), rubric, f, color)
    d.text((64, HT - 66), f"{i:02d}", font=font("semibold", 22), fill=color)
    d.line([(110, HT - 54), (170, HT - 54)], fill=color, width=1)
    d.text((182, HT - 66), f"{n:02d}", font=font("light", 22), fill=color)

def photo(name, size, center=(0.5, 0.5), zoom=1.0):
    ph = Image.open(IN + "/" + name).convert("RGB")
    if zoom > 1:
        w, h = ph.size; cw, ch = int(w / zoom), int(h / zoom)
        cx, cy = int(w * center[0]), int(h * center[1])
        x0 = max(0, min(w - cw, cx - cw // 2)); y0 = max(0, min(h - ch, cy - ch // 2))
        ph = ph.crop((x0, y0, x0 + cw, y0 + ch))
    ph = ImageOps.fit(ph, size, Image.LANCZOS, centering=center)
    gray = ImageOps.grayscale(ph).convert("RGB")
    ph = Image.blend(ph, gray, 0.12)
    ph = Image.blend(ph, Image.new("RGB", size, (70, 52, 36)), 0.06)
    return ph

def grad(img, top, start, end, alpha):
    g = Image.new("L", (1, HT), 0)
    for y in range(HT):
        if y >= start: g.putpixel((0, y), int(min(1, (y - start) / max(1, end - start)) * alpha))
        if y < top: g.putpixel((0, y), int((top - y) / top * 110))
    lay = Image.new("RGBA", (WD, HT), NAVY + (255,)); lay.putalpha(g.resize((WD, HT)))
    return Image.alpha_composite(img.convert("RGBA"), lay)

S = CFG["slides"]; N = len(S)
RUB = CFG["rubric"].upper()
for i, s in enumerate(S, start=1):
    t = s["type"]
    if t == "cover":
        img = grad(photo(CFG["photo"], (WD, HT), (0.5, 0.45)), 200, 520, 1240, 230); d = ImageDraw.Draw(img)
        wordmark(d, 64, 56, 40, CREAM)
        f = font("semibold", 20); w = sum(d.textlength(c, font=f) + 6 for c in RUB) - 6
        tracked(d, (WD - 64 - w, 70), RUB, f, CREAM)
        tl = title_lines(s["title"])
        lines, sz = (tl if isinstance(tl, tuple) else (tl, 112))
        fb = font("black", sz); fl = font("thin", sz)
        y = HT - 170 - 36 - 64
        y -= len(lines) * sz
        d.rectangle([64, y - 46, 64 + 70, y - 40], fill=ORANGE)
        for txt, wgt in lines:
            d.text((58, y), txt, font=fb if wgt == "b" else fl, fill=CREAM); y += sz
        y += 44
        for k, l in enumerate(wrap(d, s["sub_de"], font("light", 34), WD - 128)[:2]):
            d.text((64, y + 42 * k), l, font=font("light", 34), fill=CREAM + (210,))
        d.text((64, HT - 66), CFG["credit"], font=font("regular", 18), fill=CREAM + (150,))
        d.text((WD - 64 - 60, HT - 88), "→", font=font("thin", 56), fill=CREAM)
    elif t == "split":
        img = Image.new("RGBA", (WD, HT), CREAM + (255,))
        ph = photo(CFG["photo"], (WD, 660), tuple(s.get("focus", (0.5, 0.5))), s.get("zoom", 1.5))
        img.paste(ph, (0, 0))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 660, WD, 666], fill=ORANGE)
        y = 730
        f = font("semibold", 25); tracked(d, (64, y), s["kicker"].upper(), f, ORANGE); y += 62
        fh = font("bold", 50 if len(s["fr"]) <= 110 else 44)
        for l in wrap(d, s["fr"], fh, WD - 128): d.text((64, y), l, font=fh, fill=NAVY); y += int(fh.size * 1.28)
        y += 26
        fd = font("light", 30)
        for l in wrap(d, s["de"], fd, WD - 128): d.text((64, y), l, font=fd, fill=MUTE); y += 42
        chrome(d, i, N, NAVY, logo=CREAM)
    elif t == "number":
        img = Image.new("RGBA", (WD, HT), NAVY + (255,)); d = ImageDraw.Draw(img)
        chrome(d, i, N, CREAM, RUB)
        fbig = font("black", 470)
        bb = d.textbbox((0, 0), s["big"], font=fbig)
        if bb[2] - bb[0] > WD - 120:
            fbig = font("black", int(470 * (WD - 120) / (bb[2] - bb[0]))); bb = d.textbbox((0, 0), s["big"], font=fbig)
        d.text((56 - bb[0], 250 - bb[1]), s["big"], font=fbig, fill=ORANGE)
        y = 250 + (bb[3] - bb[1]) + 70
        d.rectangle([64, y, 64 + 70, y + 6], fill=CREAM); y += 50
        fh = font("semibold", 46)
        for l in wrap(d, s["fr"], fh, WD - 160): d.text((64, y), l, font=fh, fill=CREAM); y += 60
        y += 24
        for l in wrap(d, s["de"], font("light", 30), WD - 160): d.text((64, y), l, font=font("light", 30), fill=(170, 180, 198)); y += 42
    elif t == "quote":
        img = Image.new("RGBA", (WD, HT), CREAM + (255,)); d = ImageDraw.Draw(img)
        chrome(d, i, N, NAVY, RUB)
        d.rectangle([64, 300, 64 + 90, 308], fill=ORANGE)
        tracked(d, (64, 340), s.get("kicker", "").upper(), font("semibold", 25), ORANGE)
        y = 470
        fq = font("light", 66 if len(s["fr"]) <= 110 else 56)
        for l in wrap(d, s["fr"], fq, WD - 140):
            d.text((64, y), l, font=fq, fill=NAVY); y += int(fq.size * 1.27)
        y += 40
        d.rectangle([64, y, 64 + 40, y + 3], fill=SAGE); y += 34
        for l in wrap(d, s["de"], font("regular", 30), WD - 140): d.text((64, y), l, font=font("regular", 30), fill=MUTE); y += 42
        if s.get("by"):
            d.text((64, HT - 150), s["by"], font=font("semibold", 24), fill=NAVY)
    elif t == "end":
        img = Image.new("RGBA", (WD, HT), NAVY + (255,)); d = ImageDraw.Draw(img)
        f = font("semibold", 22); tracked(d, (64, 120), s.get("kicker", "À SUIVRE   ·   AUSBLICK"), f, ORANGE)
        fbig = font("black", 200)
        bb = d.textbbox((0, 0), s["big"], font=fbig)
        if bb[2] - bb[0] > WD - 120: fbig = font("black", int(200 * (WD - 120) / (bb[2] - bb[0])))
        d.text((56, 170), s["big"], font=fbig, fill=CREAM)
        y = 450
        fh = font("medium", 44)
        for l in wrap(d, s["fr"], fh, WD - 140): d.text((64, y), l, font=fh, fill=CREAM); y += 58
        y += 22
        for l in wrap(d, s["de"], font("light", 30), WD - 140): d.text((64, y), l, font=font("light", 30), fill=(170, 180, 198)); y += 42
        d.line([(64, HT - 430), (WD - 64, HT - 430)], fill=(60, 74, 104), width=1)
        for k, l in enumerate(wrap(d, CFG["sources"], font("regular", 22), WD - 128)):
            d.text((64, HT - 405 + k * 30), l, font=font("regular", 22), fill=(140, 150, 170))
        wordmark(d, 60, HT - 300, 120, CREAM)
        d.rectangle([64, HT - 150, 64 + 70, HT - 144], fill=ORANGE)
        tags = s.get("tags", ["Informer, inspirer, rapprocher.", "Informieren, inspirieren, verbinden."])
        d.text((64, HT - 118), tags[0], font=font("regular", 28), fill=CREAM)
        d.text((64, HT - 80), tags[1], font=font("light", 26), fill=(170, 180, 198))
        fo = font("medium", 22); d.text((WD - 64 - d.textlength("@defrancenews", font=fo), HT - 74), "@defrancenews", font=fo, fill=ORANGE)
    img.convert("RGB").save(f"{OUT}/slide{i}.jpg", quality=92)
print("slides", N)
