"""Reusable scene types for @AutomationFixMyProcess Shorts.

Every scene builder returns (duration_seconds, draw_fn). Text supports *highlight* markup
(yellow) and '\n' for forced line breaks. Keep text short: Shorts are read on phones.
"""
import math, functools
from PIL import Image, ImageDraw
from engine import *

HANDLE = "@AutomationFixMyProcess"
TAG = chip("DAILY TECH TIP", CARD2, CYAN, 34)
PURPLE = (190, 140, 255)
LABEL_COLORS = [CYAN, YELLOW, GREEN, PURPLE, RED]


def wave(layer, cx, cy, t, n=26, w=760, hmax=200, color=CYAN, active=1.0):
    d = ImageDraw.Draw(layer)
    bw = w / n
    for i in range(n):
        h = 16 + active * hmax * (0.35 + 0.65 * abs(math.sin(t * 5.3 + i * 0.7) * math.sin(t * 2.1 + i * 0.33)))
        x = cx - w / 2 + i * bw
        d.rounded_rectangle([x + 4, cy - h / 2, x + bw - 4, cy + h / 2], 8, fill=color + (255,))


# ---------- phone mockup ----------
def phone(title="Incoming call", subtitle="", status=None, typed=None, n=0, buttons=True):
    pw, ph = 540, 1000
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, pw - 1, ph - 1], 80, fill=(6, 7, 16, 255), outline=(90, 96, 130, 255), width=8)
    d.rounded_rectangle([pw / 2 - 80, 30, pw / 2 + 80, 70], 20, fill=(0, 0, 0, 255))
    d.text((pw / 2, 190), title, font=font(F_XBOLD, 50), fill=WHITE, anchor="mm")
    if subtitle:
        d.text((pw / 2, 250), subtitle, font=font(F_SEMI, 34), fill=MUTED, anchor="mm")
    if status:
        st = chip(status, CARD2, CYAN, 28)
        im.alpha_composite(st, (int(pw / 2 - st.width / 2), 300))
    if typed is not None:
        im.alpha_composite(card(460, 330, CARD2, 30), (40, 420))
        tx, _ = typed_text(typed, n, F_SEMI, 36, 400, WHITE, YELLOW, "left", 1.3)
        im.alpha_composite(tx, (70, 450))
    if buttons:
        for i, (kind, col) in enumerate([("x", RED), ("check", GREEN)]):
            im.alpha_composite(badge_icon(kind, 130, col), (int(pw / 2 + (-1 if i == 0 else 1) * 130 - 65), 820))
    return im


# ---------- scene types ----------
def hook(line, sub=None, visual="wave", phone_title="Unknown Caller", phone_sub="+1 (555) 013-2297", dur=3.6):
    """Opening line (first 1-2 s decide retention). visual: wave | phone | none. sub only shows with visual none."""
    ph = phone(phone_title, phone_sub, "Incoming call") if visual == "phone" else None
    def f(L, t, d, T):
        y = 470 if visual != "none" else 700
        pop(L, text_img(line, 100), W / 2, y, t, 0.0)
        if sub and visual == "none": pop(L, text(sub, F_XBOLD, 72, 900, CYAN), W / 2, 980, t, 1.0)
        x = clamp((t - 0.5) / 0.5)
        if x <= 0: return
        if visual == "wave":
            wave(L, W / 2, 1120, t, active=ease_out_cubic(x))
        elif visual == "phone":
            dr = ImageDraw.Draw(L)
            for k in range(3):
                p = ((t * 0.9 + k / 3) % 1); r = 300 + p * 260
                dr.ellipse([W / 2 - r, 1150 - r, W / 2 + r, 1150 + r], outline=CYAN + (int(110 * (1 - p) * x),), width=6)
            shake = math.sin(t * 60) * 9 * (1 if (t % 0.8) < 0.45 else 0)
            put(L, ph, W / 2 + shake, 1150, alpha=ease_out_cubic(x), scale=0.72 * (0.85 + 0.15 * ease_out_back(x)))
    return (dur, f)


def text_img(s, size, color=WHITE, maxw=940):
    return text(s, F_BLACK, size, maxw, color)


def statement(text_, sub=None, dur=3.4, size=104, sub_color=MUTED):
    """One big line + optional smaller line."""
    def f(L, t, d, T):
        pop(L, text_img(text_, size), W / 2, 720, t, 0.0)
        if sub: pop(L, text(sub, F_XBOLD, 72, 900, sub_color), W / 2, 960 if len(text_) < 40 else 1020, t, 0.9)
    return (dur, f)


def steps(title, items, highlight_last=True, per=1.6, dur=None, starts=None):
    """Numbered how-to cards (max 5). Each item <= ~32 chars. starts: optional reveal time per item (voice sync)."""
    n = len(items)
    hgt = 150 if n <= 4 else 140
    gap = 190 if n <= 4 else 168
    top = 640 if n <= 4 else 590
    dur = dur or round(0.6 + per * n + 1.6, 1)
    def f(L, t, d, T):
        pop(L, text_img(title, 100), W / 2, 390, t, 0.0)
        for i, s in enumerate(items):
            slide(L, step_card(i + 1, s, 920, hgt, CYAN, highlight_last and i == n - 1), W / 2, top + i * gap, t, starts[i] if starts else 0.6 + i * per)
    return (dur, f)


@functools.lru_cache(None)
def _row(label, body, color):
    im = card(920, 190, CARD, 34).copy()
    c = chip(label, color, BG_TOP, 32)
    im.alpha_composite(c, (30, 24))
    im.alpha_composite(text(body, F_BOLD, 50, 860, WHITE, YELLOW, "left"), (34, 24 + c.height + 12))
    return im

def labeled_rows(title, rows, per=2.0, dur=None, starts=None):
    """rows: list of (LABEL, short body <= ~34 chars). Max 4."""
    dur = dur or round(0.9 + per * len(rows) + 1.3, 1)
    def f(L, t, d, T):
        pop(L, text_img(title, 92), W / 2, 380, t, 0.0)
        for i, (lab, body) in enumerate(rows):
            slide(L, _row(lab, body, LABEL_COLORS[i % len(LABEL_COLORS)]), W / 2, 620 + i * 215, t, starts[i] if starts else 0.9 + i * per)
    return (dur, f)


def bad_example(label, quote, result, dur=4.4):
    """'Most people do X' card with red X."""
    def f(L, t, d, T):
        pop(L, text(label, F_XBOLD, 64, 900, MUTED), W / 2, 520, t, 0.0)
        c = card(920, 220, CARD, 36, RED, 5).copy()
        tx = text(quote, F_BOLD, 60, 860)
        c.alpha_composite(tx, (int(460 - tx.width / 2), int(110 - tx.height / 2 + 6)))
        pop(L, c, W / 2, 780, t, 0.4)
        pop(L, badge_icon("x", 120, RED), W / 2 + 430, 680, t, 1.3)
        pop(L, text(result, F_BLACK, 70, 900, RED), W / 2, 1030, t, 1.9)
    return (dur, f)


def good_example(label, body, result, dur=None, cps=32):
    """Green card whose text types out, then check mark + result line. body may use *highlight*."""
    typing = 0.6 + len(body) / cps
    dur = dur or round(typing + 2.4, 1)
    def f(L, t, d, T):
        pop(L, text(label, F_XBOLD, 64, 900, MUTED), W / 2, 430, t, 0.0)
        x = (t - 0.3) / 0.4
        if x > 0:
            c = card(920, 420, CARD, 36, GREEN, 5).copy()
            tx, _ = typed_text(body, (t - 0.6) * cps, F_SEMI, 52, 840, WHITE, YELLOW, "left", 1.32)
            c.alpha_composite(tx, (40, 44))
            put(L, c, W / 2, 760, alpha=ease_out_cubic(x), scale=0.85 + 0.15 * ease_out_back(x))
        pop(L, badge_icon("check", 120, GREEN), W / 2 + 430, 560, t, typing + 0.2)
        pop(L, text(result, F_BLACK, 70, 900, GREEN), W / 2, 1070, t, typing + 0.6)
    return (dur, f)


def phone_message(headline, title, subtitle, status, message, footer=None, dur=6.6):
    """Phone mockup with a typed message bubble (e.g. screened call, notification)."""
    def f(L, t, d, T):
        pop(L, text_img(headline, 78), W / 2, 400, t, 0.0)
        x = (t - 0.4) / 0.4
        if x > 0:
            put(L, phone(title, subtitle, status, message, max(0, (t - 1.0) * 26)), W / 2, 1040, alpha=ease_out_cubic(x), scale=0.72)
        if footer: pop(L, text(footer, F_XBOLD, 62, 900, MUTED), W / 2, 1490, t, 4.4)
    return (dur, f)


def chips_scene(headline, label, items, visual="hosts", dur=6.4):
    """Headline, optional two-host audio visual, then 'Great for:' chips (2-3 short items)."""
    def av(color, size=210):
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse([0, 0, size - 1, size - 1], fill=CARD2 + (255,), outline=color + (255,), width=8)
        d.ellipse([size * .33, size * .2, size * .67, size * .54], fill=color + (255,))
        d.pieslice([size * .18, size * .58, size * .82, size * 1.2], 180, 360, fill=color + (255,))
        return im
    A1, A2 = av(CYAN), av(YELLOW)
    def f(L, t, d, T):
        pop(L, text_img(headline, 80), W / 2, 420, t, 0.0)
        if visual == "hosts":
            pop(L, A1, W / 2 - 300, 860, t, 0.5); pop(L, A2, W / 2 + 300, 860, t, 0.7)
            if t > 0.9: wave(L, W / 2, 860, t, n=10, w=320, hmax=140, color=CYAN if int(t / 1.2) % 2 == 0 else YELLOW)
        elif visual == "wave":
            if t > 0.5: wave(L, W / 2, 860, t, active=ease_out_cubic(clamp((t - 0.5) / 0.5)))
        pop(L, text(label, F_XBOLD, 60, 900, MUTED), W / 2, 1140, t, 2.2)
        cs = [chip(s, CARD2, WHITE, 40) for s in items]
        gap = 22; x = W / 2 - (sum(c.width for c in cs) + gap * (len(cs) - 1)) / 2
        for i, c in enumerate(cs):
            pop(L, c, x + c.width / 2, 1270, t, 2.6 + 0.35 * i); x += c.width + gap
    return (dur, f)


def big_number(number, caption, sub=None, dur=3.6):
    """Big stat / time saved, e.g. '5 hrs' + 'saved every week'."""
    def f(L, t, d, T):
        pop(L, text(number, F_BLACK, 220, 1000, YELLOW), W / 2, 700, t, 0.0)
        pop(L, text_img(caption, 84), W / 2, 930, t, 0.5)
        if sub: pop(L, text(sub, F_XBOLD, 62, 900, MUTED), W / 2, 1120, t, 1.1)
    return (dur, f)


# ---------- end card (always last) ----------
def _icon(kind, size=200, active=False):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fg = (BG_TOP if active else WHITE) + (255,); s = size / 200
    d.ellipse([0, 0, size - 1, size - 1], fill=(YELLOW if active else CARD2) + (255,), outline=YELLOW + (255,), width=6)
    if kind == "like":
        d.rounded_rectangle([52*s, 92*s, 76*s, 150*s], 6*s, fill=fg)
        d.rounded_rectangle([84*s, 88*s, 148*s, 150*s], 16*s, fill=fg)
        d.polygon([(84*s, 96*s), (100*s, 50*s), (118*s, 52*s), (114*s, 96*s)], fill=fg)
    elif kind == "sub":
        d.pieslice([62*s, 52*s, 138*s, 140*s], 180, 360, fill=fg); d.rectangle([62*s, 95*s, 138*s, 128*s], fill=fg)
        d.rounded_rectangle([52*s, 124*s, 148*s, 138*s], 6*s, fill=fg)
        d.ellipse([90*s, 138*s, 110*s, 158*s], fill=fg); d.ellipse([93*s, 42*s, 107*s, 56*s], fill=fg)
    else:
        pts = [(132*s, 62*s), (68*s, 100*s), (132*s, 138*s)]
        d.line(pts, fill=fg, width=int(12*s))
        for x, y in pts: d.ellipse([x - 20*s, y - 20*s, x + 20*s, y + 20*s], fill=fg)
    return im

_ICONS = {}
def endcard(dur=5.4):
    if not _ICONS:
        for k in ("like", "sub", "share"):
            for a in (False, True): _ICONS[(k, a)] = _icon(k, 200, a)
    def f(L, t, d, T):
        pop(L, text("Found this useful?", F_XBOLD, 64, 900, MUTED), W / 2, 520, t, 0.0)
        pop(L, text(HANDLE, F_BLACK, 66, 1000, CYAN), W / 2, 640, t, 0.25)
        for i, (k, lab) in enumerate([("like", "Like"), ("sub", "Subscribe"), ("share", "Share")]):
            cx = W / 2 + (i - 1) * 300; appear = 0.6 + 0.25 * i; press = 1.4 + 0.55 * i
            x = (t - appear) / 0.38
            if x <= 0: continue
            active = t >= press
            bump = 1 + 0.18 * math.exp(-(t - press) * 9) * math.sin((t - press) * 30) if active else 1
            put(L, _ICONS[(k, active)], cx, 960, alpha=ease_out_cubic(x * 1.6), scale=(0.7 + 0.3 * ease_out_back(x)) * bump)
            put(L, text(lab, F_XBOLD, 50, 400, YELLOW if active else WHITE), cx, 1120, alpha=ease_out_cubic(x * 1.6))
        pop(L, text("for a new tech tip *every day*", F_BOLD, 56, 900, MUTED), W / 2, 1280, t, 3.2)
        pop(L, card(860, 110, CARD2, 55), W / 2, 1420, t, 3.4)
        pop(L, text("What topic do you want *tips on?*", F_XBOLD, 48, 820, WHITE), W / 2, 1424, t, 3.4)
    return (dur, f)


# ---------- tap-through phone demo ----------
PW, PH = 640, 900  # phone size on screen

@functools.lru_cache(None)
def _demo_screen(title, rows, tap, toggle, pressed, on, back):
    """One phone screen: large title + grouped rows. rows: tuple of labels ('' = blank placeholder row)."""
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, PW - 1, PH - 1], 86, fill=(12, 13, 22, 255), outline=(95, 100, 135, 255), width=9)
    d.rounded_rectangle([PW / 2 - 85, 30, PW / 2 + 85, 72], 21, fill=(0, 0, 0, 255))
    d.text((70, 52), "9:41", font=font(F_BOLD, 30), fill=WHITE, anchor="lm")
    y = 120
    if back:
        d.text((48, y + 20), "‹ Back", font=font(F_SEMI, 32), fill=CYAN, anchor="lm")
    y += 62
    tt = text(title, F_BLACK, 56, PW - 90, WHITE, YELLOW, "left")
    im.alpha_composite(tt, (44, y)); y += tt.height + 24
    rh, x0, x1 = 108, 28, PW - 28
    d.rounded_rectangle([x0, y, x1, y + rh * len(rows)], 30, fill=(30, 32, 48, 255))
    for i, lab in enumerate(rows):
        ry = y + i * rh
        if i == tap and pressed:
            d.rounded_rectangle([x0 + 4, ry + 4, x1 - 4, ry + rh - 4], 26, fill=CYAN + (70,), outline=CYAN + (255,), width=4)
        if i: d.line([(x0 + 30, ry), (x1 - 20, ry)], fill=(60, 64, 86, 255), width=2)
        cy = ry + rh / 2
        if lab:
            col = (YELLOW if (i == tap and pressed) else WHITE)
            room = (x1 - x0) - 68 - (150 if (i == tap and toggle) else 40); fs = 42
            while fs > 30 and d.textlength(lab, font=font(F_BOLD, fs)) > room: fs -= 2   # long exact menu names shrink to fit
            d.text((x0 + 34, cy), lab, font=font(F_BOLD, fs), fill=col, anchor="lm")
        else:
            w = 170 + (i * 97) % 150
            d.rounded_rectangle([x0 + 34, cy - 12, x0 + 34 + w, cy + 12], 12, fill=(70, 74, 100, 255))
        if i == tap and toggle:
            sw, sh = 104, 60; sx = x1 - 34 - sw
            d.rounded_rectangle([sx, cy - sh / 2, sx + sw, cy + sh / 2], sh // 2, fill=(GREEN if on else (80, 84, 108)) + (255,))
            kx = sx + sw - sh / 2 if on else sx + sh / 2
            d.ellipse([kx - 25, cy - 25, kx + 25, cy + 25], fill=WHITE + (255,))
        else:
            d.text((x1 - 40, cy), "›", font=font(F_BOLD, 44), fill=(120, 124, 150, 255), anchor="mm")
    return im, y, rh


def tap_demo(headline, screens, per=2.4, dur=None, starts=None, instant=False):
    """Phone that taps through screens step by step (generic UI, no logos).
    screens: [{"title": "Settings", "rows": ["Wi-Fi", "", "Focus"], "tap": 2, "toggle": false, "caption": "Tap *Focus*"}]
    Rows you haven't verified must be "" (shown as blank placeholder bars). Max 6 rows, labels <= ~22 chars.
    caption (optional, per screen) replaces the headline while that screen is shown."""
    n = len(screens)
    dur = dur or round(0.5 + per * n + 0.9, 1)
    scr = [(s["title"], tuple(s["rows"]), int(s["tap"]), bool(s.get("toggle")), s.get("caption") or headline) for s in screens]
    offs = [s.get("toggle") == "off" for s in screens]   # "toggle": "off" = switch starts on and turns off
    PCY = 960  # phone centre y (phone spans ~510-1410, clear of the bottom 20%)
    st = list(starts) if starts else [0.5 + i * per for i in range(n)]
    def f(L, t, d, T):
        k = max([0] + [i for i in range(n) if t >= st[i]]); u = max(0, t - st[k])
        title, rows, tap, toggle, cap = scr[k]
        # caption: pop in again for each new screen
        capim = text(cap, F_BLACK, 76, 960, WHITE, YELLOW)
        if instant and not k: put(L, capim, W / 2, 330)
        else: pop(L, capim, W / 2, 330, u if k else t, 0.0)
        pressed = u > 0.85
        on = toggle and (u <= 1.15 if offs[k] else u > 1.15)
        im, y0, rh = _demo_screen(title, rows, tap, toggle, pressed, on, k > 0)
        # slide in from the right for screens after the first
        e = ease_out_cubic(u / 0.4) if k else (1.0 if instant else ease_out_cubic(t / 0.5))
        dx = (1 - e) * (420 if k else 0)
        put(L, im, W / 2 + dx, PCY, alpha=e if not k else 1.0)
        # finger tap ring
        if 0.55 < u < 1.7:
            p = clamp((u - 0.55) / 0.3)
            tx = W / 2 + PW / 2 - 120  # right side of the row (over the chevron / switch)
            ty = PCY - PH / 2 + y0 + tap * rh + rh / 2
            dr = ImageDraw.Draw(L)
            r = 46 - 10 * ease_out_cubic(clamp((u - 0.85) / 0.2))
            ring = 46 + 50 * clamp((u - 0.85) / 0.5)
            a = int(255 * p * (1 - clamp((u - 1.4) / 0.3)))
            dr.ellipse([tx - r, ty - r, tx + r, ty + r], fill=(255, 255, 255, int(a * 0.55)), outline=(255, 255, 255, a), width=5)
            if u > 0.85:
                ra = int(a * (1 - clamp((u - 0.85) / 0.5)))
                dr.ellipse([tx - ring, ty - ring, tx + ring, ty + ring], outline=CYAN + (ra,), width=5)
    return (dur, f)


def outro(line="Follow for a new tech tip *every day*", dur=2.0):
    """v2 closing beat (replaces the 5.4 s end card): handle + one short line, ~2 s, spoken."""
    if not _ICONS:
        for k in ("like", "sub", "share"):
            for a in (False, True): _ICONS[(k, a)] = _icon(k, 200, a)
    def f(L, t, d, T):
        put(L, text(HANDLE, F_BLACK, 66, 1000, CYAN), W / 2, 560)
        put(L, text(line, F_BLACK, 84, 940), W / 2, 760)
        press = 0.7; active = t >= press
        bump = 1 + 0.18 * math.exp(-(t - press) * 9) * math.sin((t - press) * 30) if active else 1
        put(L, _ICONS[("sub", active)], W / 2, 1060, scale=bump)
    return (dur, f)


def neon_hook(**kw):
    """Animated neon opening matching the thumbnail: lines (2), icon, sub, color, dur. See engine/neon.py."""
    import neon
    return neon.neon_hook(**kw)


from demos import demo

BUILDERS = {"neon_hook": neon_hook, "hook": hook, "statement": statement, "steps": steps, "labeled_rows": labeled_rows,
            "bad_example": bad_example, "good_example": good_example, "phone_message": phone_message,
            "chips": chips_scene, "big_number": big_number, "tap_demo": tap_demo, "outro": outro, "demo": demo}
