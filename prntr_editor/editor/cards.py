"""cards.py - full-screen explainer cards in the "cream card" style (owner 2026-12-12: "edit it the way it's edited in
her videos", after the Lafs video): a warm cream background, white rounded cards with a soft shadow, small grey
uppercase labels, big dark numbers (a red strike-through on the old one), red pill tags, a white caption pill,
a faded "other side" card for comparisons, screenshots on cards with red circles, before -> after with a red arrow.

Use: python3 -m editor cards SPEC.json --out DIR   ->  DIR/<name>.png (1920x1080), one per card in SPEC.
Then put them in plan.json as inserts with "kenburns": false (the cards sit still; the engine fades them in and out),
and "pip": true on a screenshot card when the speaker should stay in the corner.

SPEC = {"cards": [{"name": "...", "type": "stat" | "compare" | "ladder" | "title" | "list" | "shot" | "before_after",
                   ...fields below...}]}
  stat          label, value, strike (bool), note (white pill under the card), tag (red pill above)
  compare       left {label, text}, right {label, text} (right one faded), tag, note
  ladder        items [{value, label}] (rising cards, left to right), tag, note
  title         tag, text (one big line or two), note
  list          tag, label, items ["...", ...] (up to 5 rows with a red check), note
  shot          image (path), tag, note, circles [[x, y, r]] in 0..1 of the image, blur (bool: blurred = "later in
                this video" teaser)
  before_after  before (path), after (path), tag, note, circles_before / circles_after
"""
import json
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
BG = (244, 239, 230)
CARD = (255, 255, 255)
FADE_CARD = (248, 244, 238)
INK = (28, 28, 30)
GREY = (150, 146, 140)
FADE_INK = (190, 183, 173)
FADE_LABEL = (226, 150, 150)
RED = (224, 40, 58)
FONT_DIR = os.path.join(os.path.dirname(__file__), "assets", "fonts")


def _font(size, weight="Bold"):
    for name in (f"InterDisplay-{weight}.otf", "InterDisplay-Bold.otf"):
        p = os.path.join(FONT_DIR, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _canvas():
    return Image.new("RGB", (W, H), BG)


def _shadowed_card(im, box, fill=CARD, radius=30, shadow=True):
    x0, y0, x1, y1 = box
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y0 + 18, x1 + 6, y1 + 22), radius, fill=(70, 55, 40, 70))
        sh = sh.filter(ImageFilter.GaussianBlur(26))
        im.paste(sh, (0, 0), sh)
    ImageDraw.Draw(im).rounded_rectangle(box, radius, fill=fill)


def _wrap(draw, text, font, width):
    words, lines, cur = str(text).split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _label(draw, xy, text, fill=GREY, size=26):
    f = _font(size, "Bold")
    x, y = xy
    for ch in str(text).upper():
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + 3          # letter-spaced, like the reference
    return y + size + 6


def _pill(im, center, text, red=True, size=34, pad=(28, 14)):
    d = ImageDraw.Draw(im)
    f = _font(size, "Bold")
    tw = d.textlength(str(text).upper() if red else str(text), font=f)
    txt = str(text).upper() if red else str(text)
    cx, cy = center
    box = (cx - tw / 2 - pad[0], cy - size / 2 - pad[1], cx + tw / 2 + pad[0], cy + size / 2 + pad[1] + 4)
    if not red:
        _shadowed_card(im, tuple(int(v) for v in box), radius=14)
    else:
        d.rounded_rectangle(box, 12, fill=RED)
    d.text((cx - tw / 2, cy - size / 2 - 2), txt, font=f, fill=(255, 255, 255) if red else INK)


def _text_block(draw, xy, text, size, width, fill=INK, weight="Bold", gap=1.18):
    f = _font(size, weight)
    x, y = xy
    for line in _wrap(draw, text, f, width):
        draw.text((x, y), line, font=f, fill=fill)
        y += int(size * gap)
    return y


def _fit_font(draw, text, width, start, weight="Black", floor=40):
    size = start
    while size > floor and draw.textlength(str(text), font=_font(size, weight)) > width:
        size -= 4
    return _font(size, weight), size


def _fit(path, w, h):
    im = Image.open(path).convert("RGB")
    k = min(w / im.width, h / im.height)
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)


def _circles(draw, ox, oy, iw, ih, circles):
    for c in circles or []:
        x, y, r = float(c[0]), float(c[1]), float(c[2] if len(c) > 2 else 0.06)
        cx, cy, rr = ox + x * iw, oy + y * ih, r * iw
        draw.ellipse((cx - rr * 1.4, cy - rr * 0.6, cx + rr * 1.4, cy + rr * 0.6), outline=RED, width=5)


# ------------------------------------------------------------------ card types
def stat(c):
    im = _canvas()
    d = ImageDraw.Draw(im)
    val = str(c.get("value", ""))
    f, fs = _fit_font(d, val, 1300, 140)
    cw = int(max(800, d.textlength(val, font=f) + 160))
    box = (300, 330, 300 + cw, 760)
    _shadowed_card(im, box)
    d = ImageDraw.Draw(im)
    y = _label(d, (box[0] + 60, box[1] + 55), c.get("label", ""))
    d.text((box[0] + 55, y + 10), val, font=f, fill=INK)
    if c.get("strike"):
        tw = d.textlength(val, font=f)
        sy = y + 10 + int(fs * 0.68)
        d.line((box[0] + 45, sy, box[0] + 65 + tw, sy - 6), fill=RED, width=12)
    if c.get("sub"):
        _text_block(d, (box[0] + 60, y + 200), c["sub"], 44, box[2] - box[0] - 120, weight="Bold")
    if c.get("tag"):
        _pill(im, ((box[0] + box[2]) // 2, box[1] - 70), c["tag"])
    if c.get("note"):
        _pill(im, ((box[0] + box[2]) // 2 + 40, box[3] + 30), c["note"], red=False, size=32)
    return im


def compare(c):
    im = _canvas()
    L, R = c.get("left", {}), c.get("right", {})
    lb, rb = (150, 330, 890, 760), (1040, 350, 1770, 740)
    _shadowed_card(im, rb, fill=FADE_CARD)
    _shadowed_card(im, lb)
    d = ImageDraw.Draw(im)
    y = _label(d, (lb[0] + 60, lb[1] + 60), L.get("label", ""))
    _text_block(d, (lb[0] + 60, y + 20), L.get("text", ""), 64, lb[2] - lb[0] - 120)
    y = _label(d, (rb[0] + 60, rb[1] + 60), R.get("label", ""), fill=FADE_LABEL)
    _text_block(d, (rb[0] + 60, y + 20), R.get("text", ""), 64, rb[2] - rb[0] - 120, fill=FADE_INK)
    if c.get("tag"):
        _pill(im, (W // 2, 220), c["tag"])
    if c.get("note"):
        _pill(im, (W // 2, 880), c["note"], red=False, size=32)
    return im


def ladder(c):
    im = _canvas()
    items = c.get("items", [])[:4]
    n = max(1, len(items))
    w, gap = (520 if n >= 3 else 600), 50
    x0 = (W - (n * w + (n - 1) * gap)) // 2
    d = ImageDraw.Draw(im)
    for i, it in enumerate(items):
        h = 300 + i * 80
        top = 800 - h
        box = (x0 + i * (w + gap), top, x0 + i * (w + gap) + w, 800)
        _shadowed_card(im, box)
        d = ImageDraw.Draw(im)
        vf, _ = _fit_font(d, str(it.get("value", "")), w - 90, 96)
        d.text((box[0] + 45, box[1] + 45), str(it.get("value", "")), font=vf, fill=INK)
        _text_block(d, (box[0] + 48, box[1] + 165), it.get("label", ""), 34, w - 90, fill=GREY, weight="Bold")
    if c.get("tag"):
        tw = d.textlength(str(c["tag"]).upper(), font=_font(34))
        _pill(im, (x0 + int(tw / 2) + 28, 800 - 300 - 80 * (n - 1) - 60 if n > 2 else 330), c["tag"])
    if c.get("note"):
        _pill(im, (W // 2, 900), c["note"], red=False, size=32)
    return im


def title(c):
    im = _canvas()
    d = ImageDraw.Draw(im)
    f = _font(110, "Black")
    lines = _wrap(d, c.get("text", ""), f, 1500)
    total = len(lines) * 128
    y = (H - total) // 2
    for line in lines:
        tw = d.textlength(line, font=f)
        d.text(((W - tw) / 2, y), line, font=f, fill=INK)
        y += 128
    if c.get("tag"):
        _pill(im, (W // 2, (H - total) // 2 - 90), c["tag"])
    if c.get("note"):
        _pill(im, (W // 2, y + 70), c["note"], red=False, size=32)
    return im


def lst(c):
    im = _canvas()
    items = c.get("items", [])[:5]
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    rows = sum(max(1, len(_wrap(probe, it, _font(50), 1160 - 220))) for it in items)
    box = (380, 230, 1540, 230 + 130 + rows * 59 + len(items) * 60)
    _shadowed_card(im, box)
    d = ImageDraw.Draw(im)
    y = _label(d, (box[0] + 70, box[1] + 55), c.get("label", "")) + 20
    for it in items:
        d.text((box[0] + 70, y), "✓", font=_font(52, "Black"), fill=RED)
        y = max(y + 90, _text_block(d, (box[0] + 140, y), it, 50, box[2] - box[0] - 220)) + 30
    if c.get("tag"):
        _pill(im, (W // 2, box[1] - 70), c["tag"])
    if c.get("note"):
        _pill(im, (W // 2, box[3] + 60), c["note"], red=False, size=32)
    return im


def shot(c):
    im = _canvas()
    box = (180, 140, 1740, 900)
    _shadowed_card(im, box, radius=26)
    img = _fit(c["image"], box[2] - box[0] - 60, box[3] - box[1] - 60)
    if c.get("blur"):
        img = img.filter(ImageFilter.GaussianBlur(14))
    ox = box[0] + (box[2] - box[0] - img.width) // 2
    oy = box[1] + (box[3] - box[1] - img.height) // 2
    im.paste(img, (ox, oy))
    _circles(ImageDraw.Draw(im), ox, oy, img.width, img.height, c.get("circles"))
    if c.get("tag"):
        _pill(im, (W // 2, 970), c["tag"])
    if c.get("note"):
        _pill(im, (W // 2, 80), c["note"], red=False, size=32)
    return im


def before_after(c):
    im = _canvas()
    boxes = ((110, 300, 870, 820), (1050, 300, 1810, 820))
    d = ImageDraw.Draw(im)
    for (path, circ, lab), box in zip(((c["before"], c.get("circles_before"), "BEFORE"),
                                       (c["after"], c.get("circles_after"), "AFTER")), boxes):
        _label(d, (box[0], box[1] - 50), lab)
        _shadowed_card(im, box, radius=24)
        img = _fit(path, box[2] - box[0] - 40, box[3] - box[1] - 40)
        ox = box[0] + (box[2] - box[0] - img.width) // 2
        oy = box[1] + (box[3] - box[1] - img.height) // 2
        im.paste(img, (ox, oy))
        d = ImageDraw.Draw(im)
        _circles(d, ox, oy, img.width, img.height, circ)
    d.line((900, 560, 1010, 560), fill=RED, width=10)
    d.polygon([(1020, 560), (990, 540), (990, 580)], fill=RED)
    if c.get("tag"):
        _pill(im, (W // 2, 180), c["tag"])
    if c.get("note"):
        _pill(im, (W // 2, 930), c["note"], red=False, size=32)
    return im


TYPES = {"stat": stat, "compare": compare, "ladder": ladder, "title": title, "list": lst, "shot": shot,
         "before_after": before_after}


def render(spec, out_dir):
    """-> [paths] for every card in spec (a dict with "cards", or a path to one)."""
    if isinstance(spec, str):
        base = os.path.dirname(os.path.abspath(spec))
        with open(spec, encoding="utf-8") as fh:
            spec = json.load(fh)
    else:
        base = os.getcwd()
    os.makedirs(out_dir, exist_ok=True)
    out = []
    for i, c in enumerate(spec.get("cards", [])):
        c = dict(c)
        for k in ("image", "before", "after"):
            if c.get(k) and not os.path.isabs(c[k]):
                c[k] = os.path.join(base, c[k])
        im = TYPES[c.get("type", "title")](c)
        p = os.path.join(out_dir, f"{c.get('name') or f'card_{i + 1:02d}'}.png")
        im.save(p)
        out.append(p)
    return out
