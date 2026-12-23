"""v2 `demo` scenes: SHOW the tip happening, from frame 0 (no title card).

Spec: {"type": "demo", "kind": "sheet", "phases": [{"headline": "...", "state": "dupes", ...}], "vo": ["line per phase", ...]}
Each phase starts exactly when its voice line starts. phase[0].headline is the hook (<= 8 words).
kinds and states
  sheet    data=[[..],..] on the scene; dupes | select | ribbon(tab, button) | dialog | clean | copy
  search   full | type(query, results=[[name,size],..]) | delete | trash
  devices  share: play | panel | button | near | done     transfer: flow | radios | near | prompt | plug
  desktop  click | control | tap | settings(title, rows, tap)
  tv       smooth | setting(brand, name, value_off)
  keys     keys=["Win","Ctrl",..] on the scene; black | press | wake | restart   (PC screen + keyboard combo)
  chat     sc: subject (emoji name), question, answer_title; photo | attach(menu label) | ask | answer   (AI chat app on a phone)
Unverified menu rows must be "" (drawn as blank bars). Numbers/names in the mockups are sample data.
"""
import functools, io, math
from PIL import Image, ImageDraw
from engine import *

BLUE = (70, 140, 255)
INK = (12, 13, 22)


@functools.lru_cache(None)
def emoji(name, size):
    from playwright.sync_api import sync_playwright
    import make_thumb
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": size, "height": size})
        pg.set_content(f'<body style="margin:0;background:transparent">{make_thumb.icon_svg(name)}</body>')
        im = Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert("RGBA"); b.close()
    return im


def box(L, x0, y0, x1, y1, fill, r=30, outline=None, w=4):
    im = Image.new("RGBA", (max(1, int(x1 - x0)), max(1, int(y1 - y0))), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=fill, outline=outline, width=w)
    put(L, im, (x0 + x1) / 2, (y0 + y1) / 2)

def label(L, s, x, y, size=46, color=WHITE, anchor="lm", f=F_BOLD):
    ImageDraw.Draw(L).text((x, y), s, font=font(f, size), fill=tuple(color)[:3] + ((color[3],) if len(color) > 3 else (255,)), anchor=anchor)

def ring(L, x, y, u, at=0.7):
    """Finger tap: appears, presses at `at`, ripples."""
    if u < at - 0.35 or u > at + 0.7: return
    im = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = 44 if u < at else 36
    d.ellipse([130 - r, 130 - r, 130 + r, 130 + r], fill=(255, 255, 255, 150), outline=(255, 255, 255, 255), width=5)
    if u > at:
        q = clamp((u - at) / 0.5); rr = 40 + 80 * q
        d.ellipse([130 - rr, 130 - rr, 130 + rr, 130 + rr], outline=YELLOW + (int(255 * (1 - q)),), width=7)
    put(L, im, x, y)

def cursor(L, x, y):
    p = [(0, 0), (0, 62), (15, 48), (26, 72), (38, 67), (27, 43), (47, 43)]
    ImageDraw.Draw(L).polygon([(x + a * 1.3, y + b * 1.3) for a, b in p], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=4)

def bar(L, x, y, w): box(L, x, y - 11, x + w, y + 11, (90, 96, 130, 255), 11)


# ---------- sheet ----------
def sheet(L, ph, u, T, sc, prev):
    data = sc["data"]; n = len(data); rh = 98; x0, x1 = 70, 1010; y0 = 530
    s = ph["state"]; cw = [350, 330, 260]
    seen, dup = set(), []
    for r in data: dup.append(tuple(r) in seen); seen.add(tuple(r))
    gone = ease_in_out((u - 0.35) / 0.6) if s == "clean" else (1 if s in ("copy", "after") else 0)
    if s == "copy":
        e = ease_out_back(clamp((u - .3) / .5))
        box(L, x0 + 40 * e, y0 - 40 * e, x1 + 40 * e, y0 + rh * (n + 1 - sum(dup)) - 40 * e, (40, 74, 66, 255), 22, GREEN + (255,), 5)
    vis = (n + 1) - gone * sum(dup)
    box(L, x0, y0, x1, y0 + rh * vis, (246, 248, 252, 255), 22)
    box(L, x0, y0, x1, y0 + rh, (30, 120, 80, 255), 22)
    for c, h in enumerate(sc.get("header", ["Name", "City", "Amount"])): label(L, h, x0 + 30 + sum(cw[:c]), y0 + rh / 2, 46)
    y = y0 + rh
    for i, r in enumerate(data):
        hh = rh * (1 - gone) if dup[i] else rh
        if hh > 4:
            a = int(255 * (1 - gone)) if dup[i] else 255
            if dup[i] and gone < 1: box(L, x0 + 6, y + 4, x1 - 6, y + hh - 4, RED + (int(a * (.62 + .3 * math.sin(T * 9))),), 12)
            elif s == "select" and u > i * .06: box(L, x0 + 6, y + 2, x1 - 6, y + hh - 2, BLUE + (80,), 6)
            if hh > 50:
                for c, v in enumerate(r): label(L, v, x0 + 30 + sum(cw[:c]), y + hh / 2, 44, ((255, 255, 255) if dup[i] else INK) + (a,), f=F_SEMI)
        y += hh
        ImageDraw.Draw(L).line([(x0 + 10, y), (x1 - 10, y)], fill=(205, 212, 225, 255), width=2)
    if s == "select": box(L, x0 - 4, y0 - 4, x1 + 4, y0 + rh * vis + 4, None, 24, BLUE + (255,), 9)
    if s == "ribbon":
        e = ease_out_cubic(u / .35); yy = 760 + 200 * (1 - e)
        box(L, 50, yy, 1030, yy + 330, (28, 32, 48, 250), 30, WHITE + (255,), 4)
        for i, t in enumerate(["", ph["tab"], ""]):
            cx = 200 + i * 340
            if t:
                box(L, cx - 110, yy + 26, cx + 110, yy + 106, (GREEN if u > .7 else CARD2) + (255,), 20); label(L, t, cx, yy + 66, 50, INK if u > .7 else WHITE, "mm")
            else: bar(L, cx - 60, yy + 66, 120)
        if u > .85: 
            on = u > 1.6
            box(L, 190, yy + 150, 890, yy + 280, (YELLOW if on else CARD2) + (255,), 26); label(L, ph["button"], 540, yy + 215, 58, INK if on else WHITE, "mm")
        ring(L, 540, yy + 66, u, .7); ring(L, 760, yy + 225, u, 1.6)
    if s == "dialog":
        e = ease_out_back(clamp(u / .35)); im = Image.new("RGBA", (800, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 799, 639], 34, fill=(28, 32, 48, 255), outline=WHITE + (255,), width=5)
        d.text((44, 66), "Columns", font=font(F_BLACK, 56), fill=WHITE, anchor="lm")
        for i, h in enumerate(sc.get("header", ["Name", "City", "Amount"])):
            yy = 170 + i * 105; on = u > .4 + i * .25
            d.rounded_rectangle([46, yy - 32, 110, yy + 32], 14, fill=(GREEN if on else CARD2) + (255,))
            if on: d.line([(60, yy), (74, yy + 16), (98, yy - 16)], fill=INK, width=9)
            d.text((140, yy), h, font=font(F_BOLD, 50), fill=WHITE, anchor="lm")
        d.rounded_rectangle([540, 510, 750, 600], 24, fill=YELLOW + (255,)); d.text((645, 555), "OK", font=font(F_BLACK, 50), fill=INK, anchor="mm")
        put(L, im, 540, 960, scale=.8 + .2 * e)


# ---------- search ----------
def search(L, ph, u, T, sc, prev):
    s = ph["state"]; res = sc["results"]
    lvl = .98 if s != "trash" else .98 - .45 * ease_in_out((u - .7) / .8)
    col = RED if lvl > .8 else GREEN
    y = 560
    box(L, 70, y, 1010, y + 70, CARD2 + (255,), 35)
    box(L, 70, y, 70 + 940 * lvl, y + 70, col + (int(225 + 30 * math.sin(T * 8)),), 35)
    label(L, "Storage", 100, y + 35, 40, INK, f=F_BLACK)
    if s == "full":
        k = 1 + .05 * math.sin(T * 7)
        put(L, emoji("envelope", 300), 540 + 14 * math.sin(T * 22) * math.exp(-u * .6), 1010, scale=k * 1.5)
        for i in range(5):
            a = T * 1.3 + i * 1.257; put(L, emoji("envelope", 150), 540 + 390 * math.cos(a), 1010 + 300 * math.sin(a), scale=.8)
        return
    q = ph.get("query") or (prev or {}).get("query") or sc["query"]
    box(L, 70, 690, 1010, 810, (246, 248, 252, 255), 60)
    put(L, emoji("magnifying-glass-tilted-left", 64), 130, 750)
    c = q[: int(u * 26)] if s == "type" else q
    label(L, c + ("|" if s == "type" and int(T * 3) % 2 else ""), 180, 750, 46, INK, f=F_BOLD)
    t0 = len(q) / 26 + .1
    for i, (nm, sz) in enumerate(res):
        e = ease_out_cubic((u - t0 - i * .12) / .3) if s == "type" else 1
        dx = 0
        if s == "delete":
            q1 = ease_in_out((u - .7 - i * .15) / .4); dx = 1100 * q1
        if s == "trash" or e <= 0: continue
        yy = 850 + i * 150 + 60 * (1 - e)
        sel = s == "delete" and u > .15 + i * .1
        box(L, 70 + dx, yy, 1010 + dx, yy + 130, (CARD2 if sel else CARD) + (255,), 28, (YELLOW + (255,)) if sel else None)
        if dx < 700:
            label(L, nm, 110 + dx, yy + 65, 46); label(L, sz, 970 + dx, yy + 65, 52, YELLOW, "rm", F_BLACK)
    if s == "trash":
        put(L, emoji("wastebasket", 460), 540, 1130, scale=1 + .06 * math.sin(T * 10) * math.exp(-u))
        for i in range(4):
            v = clamp((u - .1 * i) / .6)
            if v < 1: put(L, emoji("envelope", 150), 540 + (i - 1.5) * 90 * (1 - v), 860 + 200 * v, alpha=1 - v * .5, scale=1 - .5 * v)


# ---------- phones / earbuds ----------
def _phone(L, cx, cy, w, h, glow=None):
    if glow: box(L, cx - w / 2 - 14, cy - h / 2 - 14, cx + w / 2 + 14, cy + h / 2 + 14, glow + (90,), 70)
    box(L, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, INK + (255,), 58, (150, 156, 190, 255), 8)
    box(L, cx - 50, cy - h / 2 + 24, cx + 50, cy - h / 2 + 52, (0, 0, 0, 255), 14)

def _waves(L, x0, x1, y, T, col, n=5):
    for i in range(n):
        v = (T * 1.1 + i / n) % 1; x = x0 + (x1 - x0) * v; r = 15 + 5 * math.sin(T * 9 + i)
        box(L, x - r, y - r, x + r, y + r, col + (int(255 * math.sin(math.pi * v)),), int(r))

def share(L, ph, u, T, sc, prev):
    s = ph["state"]; cy = 980
    both = s in ("play", "done")
    _phone(L, 540, cy, 400, 780, CYAN if both else None)
    hx2 = 925 if both or s == "near" else 1250
    if s == "near": hx2 = 1250 - 325 * ease_out_cubic((u - .1) / .6)
    if s in ("play", "done"):
        for x1, c in ((200, CYAN), (880, YELLOW)): _waves(L, 540 + (90 if x1 > 540 else -90), x1, cy, T, c)
    bob = 12 * math.sin(T * 6)
    put(L, emoji("headphone", 300), 155, cy + bob, scale=1)
    put(L, emoji("headphone", 300), hx2, cy - bob, scale=1)
    if both:
        put(L, emoji("clapper-board", 220), 540, cy - 60, scale=1 + .05 * math.sin(T * 6))
        w = 260 * ((T * .12) % 1); box(L, 410, cy + 130, 670, cy + 146, CARD2 + (255,), 8); box(L, 410, cy + 130, 410 + max(16, w), cy + 146, YELLOW + (255,), 8)
        if s == "done": put(L, badge("check"), 540, cy + 250, scale=ease_out_back(clamp((u - .2) / .4)) or .01)
    if s == "panel":
        for i in range(4):
            bx, by = 445 + (i % 2) * 190, cy - 130 + (i // 2) * 190
            hot = i == 1; box(L, bx - 80, by - 80, bx + 80, by + 80, ((YELLOW if u > .7 else CARD2) if hot else CARD) + (255,), 36)
            if hot: put(L, emoji("headphone", 110), bx, by)
        ring(L, 635, cy - 130, u)
    if s in ("button", "near"):
        lab = "Share Audio"; at = .5 if s == "button" else 1.7
        box(L, 370, cy - 60, 710, cy + 60, (YELLOW if u > at else CARD2) + (255,), 34); label(L, lab, 540, cy, 50, INK if u > at else WHITE, "mm", F_BLACK)
        ring(L, 640, cy + 30, u, at)

def badge(kind): return badge_icon(kind, 130)

def transfer(L, ph, u, T, sc, prev):
    s = ph["state"]; cy = 980
    gap = 270 if s not in ("near",) else 270 + 90 * (1 - ease_out_cubic(u / .6))
    lx, rx = 540 - gap, 540 + gap
    _phone(L, lx, cy, 380, 760); _phone(L, rx, cy, 380, 760, YELLOW if s in ("flow", "prompt", "plug") else None)
    label(L, "OLD", lx, cy + 320, 46, MUTED, "mm", F_BLACK); label(L, "NEW", rx, cy + 320, 46, YELLOW, "mm", F_BLACK)
    ics = ["camera", "speech-balloon", "musical-note", "envelope", "framed-picture", "calendar"]
    def grid(cx, a=1.0, lim=6):
        for i, n in enumerate(ics[:lim]): put(L, emoji(n, 110), cx - 75 + (i % 2) * 150, cy - 210 + (i // 2) * 150, alpha=a)
    if s in ("flow", "plug", "near"): grid(lx)
    if s in ("flow", "plug"):
        for i, n in enumerate(ics):
            v = (T * .55 + i / 6) % 1
            put(L, emoji(n, 110), lx + (rx - lx) * ease_in_out(v), cy - 150 + (i % 3) * 140 - 90 * math.sin(math.pi * v), scale=1.15, alpha=min(1, 4 * v, 4 * (1 - v)))
    if s == "radios":
        for i, n in enumerate(["Wi-Fi", "Bluetooth"]):
            yy = cy - 120 + i * 150; on = u > .5 + i * .5
            box(L, lx - 165, yy - 58, lx + 165, yy + 58, CARD + (255,), 24); label(L, n, lx - 145, yy, 40)
            box(L, lx + 70, yy - 24, lx + 150, yy + 24, (GREEN if on else (90, 94, 120)) + (255,), 24)
            kx = lx + (126 if on else 94); box(L, kx - 20, yy - 20, kx + 20, yy + 20, WHITE + (255,), 20)
    if s == "near": label(L, "Hello", rx, cy - 40, 80, WHITE, "mm", F_BLACK)
    if s == "prompt":
        grid(lx); box(L, rx - 160, cy - 160, rx + 160, cy + 160, CARD2 + (255,), 34)
        label(L, "Transfer", rx, cy - 80, 46, WHITE, "mm", F_BLACK); label(L, "your data", rx, cy - 25, 46, WHITE, "mm", F_BLACK)
        box(L, rx - 120, cy + 40, rx + 120, cy + 125, (GREEN if u > .9 else CYAN) + (255,), 28); label(L, "Continue", rx, cy + 82, 42, INK, "mm"); ring(L, rx + 60, cy + 95, u, .9)
    if s == "plug":
        for x in (lx, rx): put(L, emoji("electric-plug", 130), x, cy + 440, scale=1 + .08 * math.sin(T * 8))


# ---------- desktop ----------
def desktop(L, ph, u, T, sc, prev):
    s = ph["state"]
    if s == "settings":
        box(L, 60, 560, 1020, 1320, (24, 27, 44, 255), 34, (150, 156, 190, 255), 5)
        for i, c in enumerate((RED, YELLOW, GREEN)): box(L, 95 + i * 50, 590, 125 + i * 50, 620, c + (255,), 15)
        label(L, ph["title"], 540, 606, 46, WHITE, "mm", F_BLACK)
        for i, r in enumerate(ph["rows"]):
            yy = 730 + i * 125; hot = i == ph["tap"] and u > .8
            box(L, 95, yy - 52, 985, yy + 52, ((YELLOW if hot else CARD) + (255,)), 22)
            if r: label(L, r, 135, yy, 52, INK if hot else WHITE)
            else: bar(L, 135, yy, 220 + (i * 97) % 200)
        ring(L, 820, 730 + ph["tap"] * 125, u, .8); return
    box(L, 60, 520, 1020, 1010, (34, 70, 140, 255), 34, (150, 156, 190, 255), 6)
    put(L, emoji("file-folder", 190), 330, 730)
    cyc = u % 2.2; at = .55; show = cyc > at
    if show:
        e = ease_out_back(clamp((cyc - at) / .22)); im = Image.new("RGBA", (420, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 419, 329], 26, fill=(246, 248, 252, 255))
        for i in range(4):
            if i == 0: d.rounded_rectangle([12, 14, 407, 82], 16, fill=BLUE + (255,))
            d.rounded_rectangle([36, 38 + i * 76, 36 + [250, 190, 290, 150][i], 60 + i * 76], 11, fill=((255, 255, 255) if i == 0 else (150, 156, 175)) + (255,))
        put(L, im, 640, 800, scale=max(.05, e))
    cursor(L, 375, 725)
    press = at - .06 < cyc < at + .3
    box(L, 250, 1060, 830, 1440, ((205, 212, 228) if not press or s == "tap" else (170, 178, 200)) + (255,), 40, WHITE + (255,), 5)
    dots = [540] if s == "control" else [480, 600]
    lift = 0 if s != "tap" else (0 if press else -36)
    for x in dots:
        box(L, x - 48, 1230 - 48 + lift, x + 48, 1230 + 48 + lift, (BLUE if press else (110, 120, 150)) + (255,), 48)
        if show and cyc < at + .6:
            q = (cyc - at) / .6; r = 50 + 60 * q; box(L, x - r, 1230 - r, x + r, 1230 + r, None, int(r), BLUE + (int(255 * (1 - q)),), 7)
    if s == "control":
        box(L, 50, 1130, 225, 1305, (YELLOW + (255,)), 30); label(L, "control", 137, 1262, 38, INK, "mm"); label(L, "^", 137, 1200, 70, INK, "mm", F_BLACK)


# ---------- tv ----------
def tv(L, ph, u, T, sc, prev):
    s = ph["state"]; x0, y0, x1, y1 = 50, 560, 1030, 1140
    box(L, x0, y0, x1, y1, (4, 5, 10, 255), 26, (160, 166, 195, 255), 10)
    for x in (260, 820): box(L, x - 60, y1, x + 60, y1 + 34, (160, 166, 195, 255), 10)
    # sample "movie": car on a road; smooth mode trails ghosts, off mode steps at film-like cadence
    off = s == "setting" and u > 1.0
    tt = math.floor(T * 12) / 12 if off else T
    box(L, x0 + 14, y0 + 14, x1 - 14, y0 + 390, (240, 130, 80, 255) if off else (95, 190, 245, 255), 14); box(L, x0 + 14, y0 + 380, x1 - 14, y1 - 14, (45, 48, 60, 255), 14)
    x = 170 + ((tt * 330) % 740)
    if not off:
        for g in range(4, 0, -1): put(L, emoji("automobile", 210).transpose(Image.FLIP_LEFT_RIGHT), max(170, x - g * 34), y0 + 370, alpha=.16)
    put(L, emoji("automobile", 210).transpose(Image.FLIP_LEFT_RIGHT), x, y0 + 370)
    if s == "setting":
        e = ease_out_cubic(u / .3); yy = 1230 + 60 * (1 - e)
        box(L, 50, yy, 1030, yy + 230, CARD + (255,), 34, YELLOW + (255,), 5)
        label(L, ph["brand"], 95, yy + 62, 44, YELLOW, f=F_BLACK); label(L, ph["name"], 95, yy + 150, 58 if len(ph["name"]) < 18 else 50, WHITE, f=F_BLACK)
        v = ph.get("value_off", "OFF") if off else ph.get("value_on", "ON")
        box(L, 800, yy + 105, 985, yy + 195, (GREEN if off else RED) + (255,), 45); label(L, v, 892, yy + 150, 52, INK, "mm", F_BLACK); ring(L, 940, yy + 160, u, 1.0)


# ---------- keys (keyboard shortcut on a PC) ----------
def keys(L, ph, u, T, sc, prev):
    s = ph["state"]; ks = sc["keys"]
    x0, y0, x1, y1 = 90, 540, 990, 1060
    box(L, x0, y0, x1, y1, (4, 5, 10, 255), 26, (160, 166, 195, 255), 10)
    box(L, 470, y1, 610, y1 + 50, (160, 166, 195, 255), 6); box(L, 380, y1 + 44, 700, y1 + 66, (160, 166, 195, 255), 10)
    awake = s == "wake" and u > .55
    if s == "wake" and .35 < u < .55: box(L, x0 + 14, y0 + 14, x1 - 14, y1 - 14, WHITE + (220,), 14)   # flicker
    if awake:
        e = ease_out_cubic((u - .55) / .4)
        box(L, x0 + 14, y0 + 14, x1 - 14, y1 - 14, (40, 90, 170, int(255 * e)), 14)
        for i, (wx, wy) in enumerate(((180, 620), (430, 700))):
            box(L, wx, wy, wx + 400, wy + 260, (246, 248, 252, int(255 * e)), 16)
            box(L, wx, wy, wx + 400, wy + 44, (BLUE if i else (120, 128, 150)) + (int(255 * e),), 16)
        box(L, x0 + 14, y1 - 74, x1 - 14, y1 - 14, (20, 24, 40, int(255 * e)), 10)
        for i in range(5): box(L, 380 + i * 70, y1 - 64, 420 + i * 70, y1 - 24, (180, 190, 220, int(255 * e)), 8)
        if u < 2.2: put(L, emoji("speaker-high-volume", 150), 870, 640, scale=1 + .1 * math.sin(T * 14))
    elif s in ("black", "press", "restart"):
        cx = 540 + 6 * math.sin(T * 3)
        label(L, "?", cx, 800, 150, (90, 96, 130, int(150 + 90 * math.sin(T * 4))), "mm", F_BLACK)
    if s == "restart":
        put(L, emoji("counterclockwise-arrows-button", 260), 540, 1350, scale=1 + .06 * math.sin(T * 6))
        return
    # keyboard row with the combo
    n = len(ks); kw = 210 if n > 3 else 260; gap = 22; tot = n * kw + (n - 1) * gap; kx0 = 540 - tot / 2; ky = 1290
    box(L, 40, ky - 150, 1040, ky + 150, (30, 34, 52, 255), 34, (90, 96, 130, 255), 4)
    for i, k in enumerate(ks):
        on = s == "wake" or (s == "press" and u > .25 + i * .45)
        dn = 8 if on else 0
        bx = kx0 + i * (kw + gap)
        box(L, bx, ky - 90 + dn, bx + kw, ky + 90 + dn, ((YELLOW if on else (205, 212, 228))) + (255,), 26)
        label(L, k, bx + kw / 2, ky + dn, 64 if len(k) < 4 else 54, INK, "mm", F_BLACK)
        if s == "press" and i < n - 1 and u > .25 + i * .45: label(L, "+", bx + kw + gap / 2, ky - 120, 60, YELLOW, "mm", F_BLACK)


# ---------- chat (AI chat app on a phone) ----------
def chat(L, ph, u, T, sc, prev):
    s = ph["state"]; cx, cy, w, h = 540, 1020, 640, 980
    _phone(L, cx, cy, w, h)
    xl, xr, top, bot = cx - w / 2 + 34, cx + w / 2 - 34, cy - h / 2 + 90, cy + h / 2 - 40
    if s == "photo":
        put(L, emoji(sc["subject"], 380), cx + 10 * math.sin(T * 2), cy - 40, scale=1 + .04 * math.sin(T * 5))
        for i in range(3):
            a = T * 2 + i * 2.1
            label(L, "?", cx + 230 * math.cos(a), cy - 40 + 260 * math.sin(a), 110, YELLOW, "mm", F_BLACK)
        return
    # input bar
    box(L, xl, bot - 100, xr, bot, CARD2 + (255,), 50)
    plus_hot = s == "attach" and u > .5
    box(L, xl + 14, bot - 86, xl + 86, bot - 14, ((YELLOW if plus_hot else (90, 96, 130))) + (255,), 36)
    label(L, "+", xl + 50, bot - 52, 64, INK, "mm", F_BLACK)
    if s == "attach":
        ring(L, xl + 50, bot - 50, u, .5)
        if u > .75:
            e = ease_out_back(clamp((u - .75) / .3))
            box(L, xl, bot - 260 - 40 * (1 - e), xr - 60, bot - 130, (28, 32, 48, 255), 24, WHITE + (255,), 3)
            hot = u > 1.6
            box(L, xl + 16, bot - 240, xr - 76, bot - 150, ((YELLOW if hot else CARD)) + (255,), 18)
            label(L, ph.get("menu", ""), xl + 40, bot - 195, 40, INK if hot else WHITE, f=F_BLACK)
            ring(L, xr - 140, bot - 195, u, 1.6)
        return
    # attached photo + question bubble
    put(L, emoji(sc["subject"], 170), xr - 100, top + 80)
    q = sc["question"]; n = len(q) if s != "ask" else int(clamp((u - .2) / 1.6) * len(q))
    lines = text(q[:n] if n else " ", F_BOLD, 40, w - 200, INK, INK, align="left")
    box(L, xl + 90, top + 180, xr, top + 200 + lines.height + 30, (YELLOW if s == "answer" else (246, 248, 252)) + (255,), 28)
    put(L, lines, xl + 90 + (xr - xl - 90) / 2, top + 205 + lines.height / 2 + 10)
    if s == "answer":
        y = top + 250 + lines.height
        label(L, sc.get("answer_title", ""), xl, y + 30, 42, CYAN, f=F_BLACK)
        for i in range(max(0, min(5, int((bot - 130 - (y + 100)) // 58)))):
            v = clamp((u - .3 - i * .25) / .3)
            if v > 0: bar(L, xl + 10, y + 100 + i * 58, (xr - xl - 40) * v * (0.55 + .4 * ((i * 37) % 10) / 10))


KINDS = {"sheet": sheet, "search": search, "share": share, "transfer": transfer, "desktop": desktop, "tv": tv,
         "keys": keys, "chat": chat}


def demo(kind, phases, starts=None, dur=None, **sc):
    fn = KINDS[kind]; st = list(starts or [i * 2.5 for i in range(len(phases))]); st[0] = 0.0
    dur = dur or st[-1] + 2.5
    def f(L, t, d, T):
        k = max(i for i in range(len(st)) if t >= st[i]); u = t - st[k]
        fn(L, phases[k], u, T, sc, phases[k - 1] if k else None)
        h = text(phases[k]["headline"], F_BLACK, phases[k].get("size", 104), 1000, WHITE, YELLOW)
        put(L, h, W / 2, 330, scale=1 + .08 * math.exp(-u * 9))
    return (dur, f)
