"""Scene types for 16:9 long-form videos (1920x1080). Import only with AFMP_WIDE=1 set.

Every builder returns (duration_seconds, draw_fn), same contract as blocks.py.
Text supports *highlight* (yellow) and '\n'.
"""
import math
from PIL import Image, ImageDraw
from engine import *
from blocks import _icon, HANDLE

assert W == 1920 and H == 1080, "set AFMP_WIDE=1 before importing blocks_wide"


def _lx(im, left):
    """Centre x that puts a left-aligned image's left edge at `left`."""
    return left + im.width / 2


def title(line, sub=None, kicker=None, dur=6.0):
    """Opening title card."""
    def f(L, t, d, T):
        if kicker: pop(L, chip(kicker, CARD2, CYAN, 36), W / 2, 300, t, 0.0)
        pop(L, text(line, F_BLACK, 118, 1600), W / 2, 500, t, 0.2)
        if sub: pop(L, text(sub, F_XBOLD, 60, 1500, CYAN), W / 2, 740, t, 1.0)
    return (dur, f)


def statement(text_, sub=None, size=96, dur=5.0):
    def f(L, t, d, T):
        pop(L, text(text_, F_BLACK, size, 1550), W / 2, 470, t, 0.0)
        if sub: pop(L, text(sub, F_XBOLD, 56, 1450, MUTED), W / 2, 700, t, 0.9)
    return (dur, f)


def _num(n, size=230):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size - 1, size - 1], fill=YELLOW + (255,))
    d.text((size / 2, size / 2 + 4), str(n), font=font(F_BLACK, int(size * 0.55)), fill=BG_TOP, anchor="mm")
    return im


def tip_intro(num, of, name, why, sub=None, dur=7.0):
    """'Setting 3 of 7' card: big number left, name + why right."""
    N = _num(num)
    def f(L, t, d, T):
        pop(L, N, 380, 520, t, 0.0)
        k = text(f"SETTING {num} OF {of}", F_BLACK, 36, 900, CYAN, align="left")
        pop(L, k, _lx(k, 620), 320, t, 0.2)
        a = text(name, F_BLACK, 88, 1180, align="left")
        b = text(why, F_BOLD, 54, 1160, WHITE, YELLOW, "left", 1.25)
        slide(L, a, _lx(a, 620), 430, t, 0.3, dx=120)
        slide(L, b, _lx(b, 620), 430 + a.height / 2 + 40 + b.height / 2, t, 1.2, dx=120)
        if sub:
            c = text(sub, F_XBOLD, 44, 1160, MUTED, YELLOW, "left")
            slide(L, c, _lx(c, 620), 430 + a.height / 2 + 90 + b.height + c.height / 2, t, 2.4, dx=120)
    return (dur, f)


def tip_steps(num, name, items, per=1.5, dur=None):
    """Left: label + 'How to turn it on'. Right: numbered step cards (max 5, <= ~34 chars)."""
    n = len(items)
    dur = dur or round(0.6 + per * n + 2.5, 1)
    hgt, gap = 112, 132
    top = 540 - (n - 1) * gap / 2
    def f(L, t, d, T):
        pop(L, _num(num, 120), 200, 360, t, 0.0)
        a = text(name, F_BLACK, 64, 600, align="left")
        h = text("How to turn it on:", F_XBOLD, 44, 600, MUTED, align="left")
        slide(L, a, _lx(a, 140), 450 + a.height / 2, t, 0.1, dx=-120)
        slide(L, h, _lx(h, 140), 450 + a.height + 30 + h.height / 2, t, 0.3, dx=-120)
        for i, s in enumerate(items):
            slide(L, step_card(i + 1, s, 1000, hgt, CYAN, i == n - 1), 1340, top + i * gap, t, 0.6 + i * per, dx=200)
    return (dur, f)


def checklist(head, items, per=0.55, dur=None):
    """Recap / overview: numbered rows in two columns."""
    n = len(items); half = (n + 1) // 2
    dur = dur or round(1.0 + per * n + 4.0, 1)
    def f(L, t, d, T):
        pop(L, text(head, F_BLACK, 84, 1600), W / 2, 210, t, 0.0)
        for i, s in enumerate(items):
            col, row = divmod(i, half)
            cx = W / 2 + (-1 if col == 0 else 1) * 440 if n > 1 else W / 2
            slide(L, step_card(i + 1, s, 840, 104, CYAN, False), cx, 390 + row * 128, t, 0.8 + i * per, dy=40, dx=0)
    return (dur, f)


_ICONS = {}
def endcard(dur=8.0):
    if not _ICONS:
        for k in ("like", "sub", "share"):
            for a in (False, True): _ICONS[(k, a)] = _icon(k, 190, a)
    def f(L, t, d, T):
        pop(L, text("Found this useful?", F_XBOLD, 60, 1400, MUTED), W / 2, 200, t, 0.0)
        pop(L, text(HANDLE, F_BLACK, 72, 1600, CYAN), W / 2, 300, t, 0.25)
        for i, (k, lab) in enumerate([("like", "Like"), ("sub", "Subscribe"), ("share", "Share")]):
            cx = W / 2 + (i - 1) * 320; appear = 0.6 + 0.25 * i; press = 1.4 + 0.55 * i
            x = (t - appear) / 0.38
            if x <= 0: continue
            active = t >= press
            bump = 1 + 0.18 * math.exp(-(t - press) * 9) * math.sin((t - press) * 30) if active else 1
            put(L, _ICONS[(k, active)], cx, 540, alpha=ease_out_cubic(x * 1.6), scale=(0.7 + 0.3 * ease_out_back(x)) * bump)
            put(L, text(lab, F_XBOLD, 48, 400, YELLOW if active else WHITE), cx, 690, alpha=ease_out_cubic(x * 1.6))
        pop(L, text("New tech & automation tips *every day*", F_BOLD, 52, 1500, MUTED), W / 2, 830, t, 3.2)
        pop(L, card(980, 100, CARD2, 50), W / 2, 950, t, 3.6)
        pop(L, text("Comment the setting you *liked most*", F_XBOLD, 46, 940, WHITE), W / 2, 954, t, 3.6)
    return (dur, f)


BUILDERS = {"title": title, "statement": statement, "tip_intro": tip_intro, "tip_steps": tip_steps,
            "checklist": checklist}
