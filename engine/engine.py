"""Tiny motion-graphics engine for vertical YouTube Shorts (1080x1920, 30fps).
Set AFMP_WIDE=1 before import for 16:9 long-form videos (1920x1080)."""
import math, os, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = (1920, 1080, 30) if os.environ.get("AFMP_WIDE") else (1080, 1920, 30)
_REPO_FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
FD = (_REPO_FONTS if os.path.exists(os.path.join(_REPO_FONTS, "InterDisplay-Black.otf")) else "/usr/share/fonts/opentype/inter") + "/"
F_BLACK = FD + "InterDisplay-Black.otf"
F_XBOLD = FD + "InterDisplay-ExtraBold.otf"
F_BOLD = FD + "InterDisplay-Bold.otf"
F_SEMI = FD + "InterDisplay-SemiBold.otf"

# Colour themes. Pick one per Short with "theme" in the spec (make_short sets AFMP_THEME before import).
# CYAN = accent colour, YELLOW = highlight colour (names kept for backwards compatibility).
THEMES = {
    "midnight": dict(BG_TOP=(9, 12, 28), BG_BOT=(18, 14, 44), MUTED=(160, 168, 200), CYAN=(61, 224, 255),
                     YELLOW=(255, 210, 63), CARD=(28, 32, 62), CARD2=(38, 44, 84),
                     BLOBS=[(61, 224, 255), (150, 80, 255), (255, 210, 63)], PATTERN="dots"),
    "ocean":    dict(BG_TOP=(4, 20, 34), BG_BOT=(6, 38, 56), MUTED=(150, 190, 205), CYAN=(72, 230, 200),
                     YELLOW=(255, 214, 92), CARD=(14, 44, 64), CARD2=(20, 60, 84),
                     BLOBS=[(40, 200, 220), (40, 120, 255), (72, 230, 200)], PATTERN="grid"),
    "sunset":   dict(BG_TOP=(30, 10, 28), BG_BOT=(58, 18, 40), MUTED=(215, 170, 185), CYAN=(255, 128, 102),
                     YELLOW=(255, 214, 110), CARD=(62, 26, 50), CARD2=(84, 36, 64),
                     BLOBS=[(255, 110, 90), (220, 60, 140), (255, 190, 80)], PATTERN="diagonal"),
    "forest":   dict(BG_TOP=(6, 22, 18), BG_BOT=(12, 38, 30), MUTED=(160, 200, 180), CYAN=(110, 232, 150),
                     YELLOW=(250, 220, 90), CARD=(18, 48, 40), CARD2=(26, 64, 52),
                     BLOBS=[(90, 220, 140), (40, 160, 200), (220, 220, 90)], PATTERN="dots"),
    "grape":    dict(BG_TOP=(20, 10, 40), BG_BOT=(40, 16, 66), MUTED=(190, 170, 220), CYAN=(255, 120, 200),
                     YELLOW=(255, 220, 100), CARD=(44, 26, 78), CARD2=(60, 36, 100),
                     BLOBS=[(255, 100, 190), (130, 90, 255), (90, 200, 255)], PATTERN="grid"),
}
THEME_NAME = os.environ.get("AFMP_THEME", "midnight")
_T = THEMES.get(THEME_NAME, THEMES["midnight"])
BG_TOP, BG_BOT, MUTED, CYAN, YELLOW, CARD, CARD2 = (_T[k] for k in ("BG_TOP", "BG_BOT", "MUTED", "CYAN", "YELLOW", "CARD", "CARD2"))
WHITE = (245, 247, 255)
RED = (255, 84, 104)
GREEN = (64, 222, 140)


@functools.lru_cache(None)
def font(path, size):
    return ImageFont.truetype(path, size)


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease_out_cubic(x):
    x = clamp(x); return 1 - (1 - x) ** 3

def ease_out_back(x, s=1.7):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1

def ease_in_out(x):
    x = clamp(x); return x * x * (3 - 2 * x)


# ---------- background ----------
def _make_bg():
    g = np.linspace(0, 1, H)[:, None, None]
    top = np.array(BG_TOP)[None, None, :]
    bot = np.array(BG_BOT)[None, None, :]
    arr = (top * (1 - g) + bot * g).repeat(W, axis=1).astype(np.uint8)
    img = Image.fromarray(arr, "RGB").convert("RGBA")
    # subtle pattern (varies by theme), drawn on an overlay so it blends instead of overwriting pixels
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pat = _T.get("PATTERN", "dots")
    if pat == "grid":
        for y in range(0, H, 90): d.line([(0, y), (W, y)], fill=(255, 255, 255, 16), width=2)
        for x in range(0, W, 90): d.line([(x, 0), (x, H)], fill=(255, 255, 255, 16), width=2)
    elif pat == "diagonal":
        for k in range(-H, W, 70): d.line([(k, 0), (k + H, H)], fill=(255, 255, 255, 14), width=2)
    else:
        for y in range(40, H, 60):  # works for both orientations
            for x in range(30, W, 60):
                d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(255, 255, 255, 70))
    img.alpha_composite(ov)
    return img

def _blob(color, r, a):
    s = r * 2 + 200
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([100, 100, 100 + 2 * r, 100 + 2 * r], fill=color + (a,))
    return im.filter(ImageFilter.GaussianBlur(90))

BG = None; BLOBS = None
def background(T):
    global BG, BLOBS
    if BG is None:
        BG = _make_bg()
        b1, b2, b3 = _T["BLOBS"]
        BLOBS = [(_blob(b1, 260, 70), 0.13, 0), (_blob(b2, 320, 80), 0.09, 2), (_blob(b3, 180, 30), 0.11, 4)]
    img = BG.copy()
    for i, (b, sp, ph) in enumerate(BLOBS):
        cx = W / 2 + math.sin(T * sp * 2 + ph) * 380
        cy = H * (0.25 + 0.25 * i) + math.cos(T * sp * 1.6 + ph) * 260
        img.alpha_composite(b, (int(cx - b.width / 2), int(cy - b.height / 2)))
    return img


# ---------- text ----------
def layout(spec, fpath, size, maxw, color=WHITE, hl=YELLOW, align="center", lh=1.12):
    """spec: text with *highlight* words and '\n' for forced breaks. Returns (items, w, h).
    items: list of (x, y, text, fill)."""
    f = font(fpath, size)
    space = f.getlength(" ")
    lines = []
    for para in spec.split("\n"):
        words = []
        on = False
        for w in para.split(" "):
            if not w: continue
            start = w.startswith("*")
            end = "*" in (w[1:] if start else w)
            if start: on = True
            clean = w.replace("*", "")
            words.append((clean, hl if on else color))
            if end: on = False
        cur, cw = [], 0
        for wd in words:
            wl = f.getlength(wd[0])
            if cur and cw + space + wl > maxw:
                lines.append((cur, cw)); cur, cw = [], 0
            cw = wl if not cur else cw + space + wl
            cur.append(wd)
        lines.append((cur, cw))
    lineh = int(size * lh)
    bw = int(max(l[1] for l in lines)) + 4
    items = []
    for i, (ws, lw) in enumerate(lines):
        x = (bw - lw) / 2 if align == "center" else 0
        for t, c in ws:
            items.append((x, i * lineh, t, c))
            x += f.getlength(t) + space
    return items, bw, lineh * len(lines) + int(size * 0.25), f


@functools.lru_cache(None)
def text(spec, fpath=F_BLACK, size=100, maxw=920, color=WHITE, hl=YELLOW, align="center", lh=1.12):
    items, bw, bh, f = layout(spec, fpath, size, maxw, color, hl, align, lh)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x, y, t, c in items:
        d.text((x, y), t, font=f, fill=c)
    return im


def typed_text(spec, n, fpath=F_SEMI, size=50, maxw=820, color=WHITE, hl=YELLOW, align="left", lh=1.3):
    items, bw, bh, f = layout(spec, fpath, size, maxw, color, hl, align, lh)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    left = n
    last = None
    for x, y, t, c in items:
        if left <= 0: break
        s = t[: int(left)]
        d.text((x, y), s, font=f, fill=c)
        last = (x + f.getlength(s), y)
        left -= len(t) + 1
    return im, last


# ---------- compositing ----------
def with_alpha(im, a):
    if a >= 0.999: return im
    if a <= 0.001: return None
    im = im.copy()
    al = im.getchannel("A").point(lambda v: int(v * a))
    im.putalpha(al)
    return im

def put(canvas, im, cx, cy, alpha=1.0, scale=1.0):
    if im is None: return
    if abs(scale - 1) > 0.002:
        nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
        im = im.resize((nw, nh), Image.BICUBIC)
    im = with_alpha(im, alpha)
    if im is None: return
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def pop(canvas, im, cx, cy, t, delay=0.0, dur=0.38):
    """Pop-in with overshoot."""
    x = (t - delay) / dur
    if x <= 0: return
    put(canvas, im, cx, cy, alpha=ease_out_cubic(x * 1.6), scale=0.7 + 0.3 * ease_out_back(x))

def slide(canvas, im, cx, cy, t, delay=0.0, dur=0.45, dx=-260, dy=0):
    x = (t - delay) / dur
    if x <= 0: return
    e = ease_out_cubic(x)
    put(canvas, im, cx + dx * (1 - e), cy + dy * (1 - e), alpha=e)


# ---------- shapes ----------
@functools.lru_cache(None)
def card(w, h, fill=CARD, r=36, outline=None, ow=4):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], r, fill=fill + (235,), outline=(outline + (255,)) if outline else None, width=ow)
    return im

@functools.lru_cache(None)
def step_card(num, label, w=900, h=128, accent=CYAN, highlight=False):
    im = card(w, h, CARD2 if highlight else CARD, 34, YELLOW if highlight else None, 5).copy()
    d = ImageDraw.Draw(im)
    r = 42
    cx, cy = 26 + r, h // 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(YELLOW if highlight else accent) + (255,))
    f = font(F_BLACK, 50)
    s = str(num)
    d.text((cx, cy), s, font=f, fill=BG_TOP, anchor="mm")
    tx = text(label, F_BOLD, 52, w - 170, YELLOW if highlight else WHITE, YELLOW, "left")
    im.alpha_composite(tx, (cx + r + 30, int(cy - tx.height / 2 + 6)))
    return im

@functools.lru_cache(None)
def chip(label, fill=CYAN, fg=BG_TOP, size=40):
    f = font(F_BLACK, size)
    tw = f.getlength(label)
    w, h = int(tw + size * 1.4), int(size * 1.9)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=fill + (255,))
    d.text((w / 2, h / 2), label, font=f, fill=fg, anchor="mm")
    return im

def badge_icon(kind, size=150, color=GREEN):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size - 1, size - 1], fill=color + (255,))
    w = size // 11
    if kind == "check":
        d.line([(size * .27, size * .52), (size * .44, size * .68), (size * .74, size * .35)], fill=BG_TOP, width=w, joint="curve")
    else:
        d.line([(size * .32, size * .32), (size * .68, size * .68)], fill=BG_TOP, width=w)
        d.line([(size * .68, size * .32), (size * .32, size * .68)], fill=BG_TOP, width=w)
    return im


# ---------- frame / render ----------
def progress(canvas, T, total):
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([60, 70, W - 60, 80], 5, fill=(255, 255, 255, 40))
    d.rounded_rectangle([60, 70, 60 + int((W - 120) * clamp(T / total)), 80], 5, fill=CYAN + (255,))


def render(scenes, out, tag=None, fade=0.22):
    """scenes: list of (duration, fn(layer, t, d, T)). Writes silent mp4."""
    total = sum(d for d, _ in scenes)
    tmp = out + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    n = int(round(total * FPS))
    starts = np.cumsum([0] + [d for d, _ in scenes])
    for i in range(n):
        T = i / FPS
        k = int(np.searchsorted(starts, T, side="right") - 1)
        k = min(k, len(scenes) - 1)
        d, fn = scenes[k]
        t = T - starts[k]
        frame = background(T)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fn(layer, t, d, T)
        a = 1.0
        if k < len(scenes) - 1 and t > d - fade:
            a = clamp((d - t) / fade)
        if a < 1: layer = with_alpha(layer, a) or Image.new("RGBA", (W, H), (0, 0, 0, 0))
        frame.alpha_composite(layer)
        if tag: put(frame, tag, W / 2, 150)
        progress(frame, T, total)
        p.stdin.write(frame.convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)
    return total


def still(scenes, T, path, tag=None):
    starts = np.cumsum([0] + [d for d, _ in scenes])
    k = min(int(np.searchsorted(starts, T, side="right") - 1), len(scenes) - 1)
    d, fn = scenes[k]
    frame = background(T)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fn(layer, T - starts[k], d, T)
    frame.alpha_composite(layer)
    if tag: put(frame, tag, W / 2, 150)
    progress(frame, T, sum(x for x, _ in scenes))
    frame.convert("RGB").save(path)
