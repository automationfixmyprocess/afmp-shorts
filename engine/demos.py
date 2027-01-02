"""v2 `demo` scenes: SHOW the tip happening, from frame 0 (no title card).

Spec: {"type": "demo", "kind": "sheet", "phases": [{"headline": "...", "state": "dupes", ...}], "vo": ["line per phase", ...]}
Each phase starts exactly when its voice line starts. phase[0].headline is the hook (<= 8 words).
kinds and states
  sheet    data=[[..],..] on the scene; dupes | select | ribbon(tab, button) | dialog | clean | copy
           AutoSum (data without duplicates, last column = numbers): byhand | below | combo(combo=["Alt","="]) | formula | total(total="$320")
  search   full | type(query, results=[[name,size],..]) | delete | trash
  devices  share: play | panel | button | near | done     transfer: flow | radios | near | prompt | plug
  desktop  click | control | tap | settings(title, rows, tap, toggle?) | start | clean   (start = Start menu with promos)
  tv       smooth | setting(brand, name, value_off)
  keys     keys=["Win","Ctrl",..] on the scene; black | press | wake | restart   (PC screen + keyboard combo)
           Mac force quit (sc: apps=[..3-4 sample app names], stuck=index): frozen | press | forcequit | gone | applemenu
  giftcard code | account | redeem(label) | camera | done   (gift card + App Store redeem flow on a phone)
  photos   dupes   (phone photo grid; 3 identical shots pulse red; sample emoji 'photos')
  mail     sc: subject; pile | hold | menu(menu) | muted | search(query)   (email app on a phone: mute a thread)
  typing   sc: message; clicky | quiet   (phone keyboard; "click" pops + speaker vs muted)
  sheet    translate (sc: translate=true, data=[[foreign, english],..], formula): foreign | formula | fill | done
  keys     Mac Finder hidden files (sc: mac=true, finder=true, files, hidden): hidden | press | shown | rehide
  typing   space-bar trackpad (sc: message, fixed, typo, at, fixed_at): typo | trackpad | fixed
  sheet    line break (sc: linebreak=true, target=row, data rows [name, "part1|part2", phone]): cramped | edit | combo(combo) | split
  keys     live captions (sc: captions=true, caption="..."): noisy | press | download | captions
  desktop  Mac three-finger drag: hold (press-and-drag struggle) | drag3 (3 fingers glide a file into a folder) | dragopts (Trackpad Options: Use trackpad for dragging on, Dragging style = Three Finger Drag, OK)
           settings(..., turn_on=true) animates the tapped toggle OFF -> ON
  battery  sc: limit (default 80); full (charging to 100%) | limit (stops at the limit line)   (phone battery)
  webmail  sc: unread (sample count); pile | search(query) | select | link(link) | read   (Gmail-style inbox in a browser: mark all as read)
  chat     sc: subject (emoji name), question, answer_title; photo | attach(menu label) | ask | answer   (AI chat app on a phone)
  texts    sc: known=[[name, preview]], spam=[[sender, preview]]; spam | screened   (phone Messages: unknown senders screened out)
  tv       dialog (sc: dialog=true, line="..."): muffled | setting(brand, name, value_off, value_on) | clear
  sheet    weekdays (sc: weekdays=true, start="2027-01-01", nrows=8): one | drag | options(items, pick) | weekdays
  findmy   dying (battery drains to 1%, screen dims) | pin (map: phone + pin, location ping)
  desktop  Windows startup apps (sc: apps=[emoji..], keep=[emoji..]): boot (app windows pile up at sign-in) | ready (few apps, check)
  sheet    dropdown (sc: dropdown=true, data=[[task, typed],..], items, picks): messy | insert | panel | chips
aod      sc: time, day; on (locked phone on a nightstand, screen still glowing) | off (screen goes fully dark)
  sheet    countdown (sc: countdown=true, data=[[event, date, days]], formula): dates | formula | fill
  keys     Mac lock (sc: mac=true, lock=true, keys=[..], doc=emoji): away | press | locked
  streamer TV home screen (Fire TV style): autoplay | menu(title, rows, tap) | toggles(title, rows) | still
  calendar sc: events=[..]; packed | path(title, rows) | buffer(options, pick) | gaps   (web calendar day view, 5-min buffer)
  storage  sc: title; full | freed   (phone storage almost full -> unused apps offloaded, data kept)
  carride  queasy | cues   (phone in a moving car; Vehicle Motion Cues dots at the screen edges)
  emojipanel sc: message, query, pick, grid; typing | press | panel | inserted   (Windows: Win + period emoji panel)
  snooze   sc: subject, when (sample); pile | hover | pick | gone | back   (Gmail-style web inbox: snooze an email)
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
def _sumsheet(L, ph, u, T, sc):
    data = sc["data"]; n = len(data); rh = 98; x0, x1 = 70, 1010; y0 = 520; s = ph["state"]; cw = [330, 330, 280]
    box(L, x0, y0, x1, y0 + rh * (n + 2), (246, 248, 252, 255), 22)
    box(L, x0, y0, x1, y0 + rh, (30, 120, 80, 255), 22)
    for c, h in enumerate(sc.get("header", ["Name", "Gift", "Amount"])): label(L, h, x0 + 30 + sum(cw[:c]), y0 + rh / 2, 46)
    cx0 = x0 + sum(cw[:2]); hl = s in ("formula",)
    for i, r in enumerate(data):
        y = y0 + rh * (i + 1)
        if hl: box(L, cx0 + 6, y + 4, x1 - 6, y + rh - 4, BLUE + (60,), 6)
        for c, v in enumerate(r): label(L, v, x0 + 30 + sum(cw[:c]), y + rh / 2, 44, INK, f=F_SEMI)
        ImageDraw.Draw(L).line([(x0 + 10, y + rh), (x1 - 10, y + rh)], fill=(205, 212, 225, 255), width=2)
    ty = y0 + rh * (n + 1)
    label(L, "Total", x0 + 30, ty + rh / 2, 46, INK, f=F_BLACK)
    if hl:   # marching dashed outline around the range
        yA, yB = y0 + rh + 4, ty - 4; d = ImageDraw.Draw(L); off = int(T * 60) % 40
        for yy in range(int(yA) - off, int(yB), 40):
            a, b = max(yA, yy), min(yB, yy + 22)
            if b > a:
                d.line([(cx0 + 4, a), (cx0 + 4, b)], fill=BLUE + (255,), width=7); d.line([(x1 - 4, a), (x1 - 4, b)], fill=BLUE + (255,), width=7)
        d.line([(cx0 + 4, yA), (x1 - 4, yA)], fill=BLUE + (255,), width=7); d.line([(cx0 + 4, yB), (x1 - 4, yB)], fill=BLUE + (255,), width=7)
    sel = s in ("below", "combo", "formula", "total")
    if s == "byhand":
        put(L, emoji("abacus", 170), 760, ty + 250 + 10 * math.sin(T * 6), scale=1 + .05 * math.sin(T * 9))
        label(L, "?" if int(T * 2) % 2 else "", cx0 + 30, ty + rh / 2, 50, RED, f=F_BLACK)
    if sel:
        fill = (GREEN + (90,)) if s == "total" and u > .5 else (255, 255, 255, 0)
        box(L, cx0 + 2, ty + 2, x1 - 2, ty + rh - 2, fill, 6, (30, 120, 80, 255), 8)
    if s == "formula":
        f = "=SUM(C2:C%d)" % (n + 1); vis = f[: max(0, int((u - .1) * 30))] if u < 1.2 else f
        label(L, vis, cx0 + 16, ty + rh / 2, 34, (30, 120, 80), f=F_BOLD)
    if s == "total":
        if u < .5: label(L, "=SUM(C2:C%d)" % (n + 1), cx0 + 16, ty + rh / 2, 34, (30, 120, 80), f=F_BOLD)
        else:
            e = ease_out_back(clamp((u - .5) / .35)); im = text(ph.get("total", sc.get("total", "")), F_BLACK, 56, 300, INK, INK)
            put(L, im, cx0 + 30 + im.width / 2, ty + rh / 2, scale=max(.05, e))
        if u > .9: put(L, badge("check"), 940, ty - 20, scale=ease_out_back(clamp((u - .9) / .4)) or .01)
    if s == "below": ring(L, cx0 + 140, ty + rh / 2, u, .7)
    if s == "combo":
        ks = ph.get("combo", ["Alt", "="]); kw = 230; gap = 120; tot = len(ks) * kw + (len(ks) - 1) * gap; kx0 = 540 - tot / 2; ky = ty + rh + 200
        for i, k in enumerate(ks):
            on = u > .25 + i * .45; dn = 8 if on else 0; bx = kx0 + i * (kw + gap)
            box(L, bx, ky - 90 + dn, bx + kw, ky + 90 + dn, (YELLOW if on else (205, 212, 228)) + (255,), 26)
            label(L, k, bx + kw / 2, ky + dn, 80, INK, "mm", F_BLACK)
            if i < len(ks) - 1 and on: label(L, "+", bx + kw + gap / 2, ky, 90, YELLOW, "mm", F_BLACK)


def _transheet(L, ph, u, T, sc):
    """GOOGLETRANSLATE (sc: translate=true, data=[[foreign, english],..], formula): foreign | formula | fill | done"""
    data = sc["data"]; n = len(data); s = ph["state"]; rh = 110; x0, x1 = 50, 1030; y0 = 640; cw = 490
    fx = sc.get("formula", '=GOOGLETRANSLATE(A2,"auto","en")')
    # formula bar
    box(L, x0, 520, x1, 600, (246, 248, 252, 255), 18); label(L, "fx", x0 + 24, 560, 40, (120, 126, 150), f=F_BLACK)
    if s == "formula": shown = fx[: int(clamp((u - .15) / 1.6) * len(fx))]
    elif s in ("fill", "done"): shown = fx
    else: shown = ""
    label(L, shown + ("|" if s == "formula" and int(T * 3) % 2 else ""), x0 + 90, 560, 40, (30, 120, 80), f=F_BOLD)
    box(L, x0, y0, x1, y0 + rh * (n + 1), (246, 248, 252, 255), 22)
    box(L, x0, y0, x1, y0 + rh, (30, 120, 80, 255), 22)
    for c, hd in enumerate(sc.get("header", ["Spanish", "English"])): label(L, hd, x0 + 30 + c * cw, y0 + rh / 2, 46)
    d = ImageDraw.Draw(L); d.line([(x0 + cw, y0 + rh), (x0 + cw, y0 + rh * (n + 1))], fill=(205, 212, 225, 255), width=2)
    for i, (a, b) in enumerate(data):
        y = y0 + rh * (i + 1)
        label(L, a, x0 + 30, y + rh / 2, 42, INK, f=F_SEMI)
        if s == "formula": t_i = 2.0 if i == 0 else 99
        elif s == "fill": t_i = -1 if i == 0 else .3 + 1.5 * i / max(1, n - 1)
        elif s == "done": t_i = -1
        else: t_i = 99
        if u > t_i:
            e = ease_out_cubic(clamp((u - t_i) / .3))
            label(L, b, x0 + cw + 30, y + rh / 2, 42, (30, 120, 80, int(255 * max(.15, e))), f=F_BOLD)
        elif s == "foreign":
            label(L, "?", x0 + cw + 60, y + rh / 2, 56, RED + (int(160 + 90 * math.sin(T * 6 + i)),), "mm", F_BLACK)
        d.line([(x0 + 10, y + rh), (x1 - 10, y + rh)], fill=(205, 212, 225, 255), width=2)
    if s in ("formula",):
        box(L, x0 + cw + 2, y0 + rh + 2, x1 - 2, y0 + 2 * rh - 2, (255, 255, 255, 0), 6, (30, 120, 80, 255), 7)
    if s == "fill":
        q = ease_in_out(clamp((u - .3) / 1.5)); yb = y0 + 2 * rh + (n - 1) * rh * q
        box(L, x0 + cw + 2, y0 + rh + 2, x1 - 2, yb - 2, BLUE + (40,), 6, BLUE + (255,), 7)
        box(L, x1 - 22, yb - 22, x1 + 4, yb + 4, BLUE + (255,), 4)
        if u < 2.0: ring(L, x1 - 9, yb - 9, .75, .7)
    if s == "foreign": put(L, emoji("face-with-monocle", 150), 900, y0 + rh * (n + 1) + 130, scale=1 + .06 * math.sin(T * 6))
    if s == "done" and u > .3: put(L, badge("check"), 900, y0 + rh * (n + 1) + 130, scale=ease_out_back(clamp((u - .3) / .4)) or .01)


def sheet(L, ph, u, T, sc, prev):
    if sc.get("translate"): return _transheet(L, ph, u, T, sc)
    if ph["state"] in ("cramped", "edit", "split") or (ph["state"] == "combo" and sc.get("linebreak")): return _linesheet(L, ph, u, T, sc)
    if ph["state"] in ("byhand", "below", "combo", "formula", "total"): return _sumsheet(L, ph, u, T, sc)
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
def _drag3(L, ph, u, T, sc):
    """Mac three-finger drag: hold (press hard + drag, struggling) | drag3 (3 fingers glide, file moves into folder) | dragopts (Trackpad Options)"""
    s = ph["state"]
    if s == "dragopts":
        box(L, 90, 560, 990, 1300, (24, 27, 44, 255), 34, (150, 156, 190, 255), 5)
        label(L, "Trackpad Options", 540, 630, 50, WHITE, "mm", F_BLACK)
        on = u > .7
        box(L, 130, 720, 950, 860, CARD2 + (255,), 22)
        im = text("Use trackpad for dragging", F_BOLD, 40, 600, WHITE, WHITE, align="left"); put(L, im, 170 + im.width / 2, 790)
        box(L, 800, 758, 920, 822, ((BLUE if on else (90, 94, 120))) + (255,), 32)
        kx = 888 if on else 832; box(L, kx - 24, 766, kx + 24, 814, WHITE + (255,), 24)
        ring(L, 860, 790, u, .7)
        label(L, "Dragging style", 150, 930, 40, MUTED, f=F_SEMI)
        hot = u > 1.6
        box(L, 130, 970, 950, 1090, ((YELLOW if hot else CARD) + (255,)), 22, None)
        label(L, "Three Finger Drag" if u > 1.4 else "", 170, 1030, 50, INK if hot else WHITE, f=F_BLACK)
        if u <= 1.4: bar(L, 170, 1030, 300)
        ring(L, 800, 1030, u, 1.4)
        ok = u > 2.5
        box(L, 700, 1150, 950, 1250, ((BLUE if ok else CARD2) + (255,)), 24); label(L, "OK", 825, 1200, 50, WHITE, "mm", F_BLACK)
        ring(L, 825, 1200, u, 2.5)
        return
    # screen with a file and a folder, trackpad below
    box(L, 60, 520, 1020, 1010, (34, 70, 140, 255), 34, (150, 156, 190, 255), 6)
    put(L, emoji("open-file-folder", 200), 820, 760)
    cyc = (u % 2.6) / 2.6 if s == "drag3" else min(1, u / 3.0) * .55
    q = ease_in_out(clamp((cyc - .1) / .6)); fx = 260 + (820 - 260) * q; fy = 780 - 30 * math.sin(math.pi * q)
    inside = cyc > .72 and s == "drag3"
    if not inside: put(L, emoji("page-facing-up", 150), fx, fy, alpha=1 - clamp((cyc - .66) / .06) if s == "drag3" else 1)
    if not inside: cursor(L, fx + 20, fy + 10)
    if inside and cyc < .95: put(L, badge("check"), 900, 640, scale=ease_out_back(clamp((cyc - .72) / .15)) or .01)
    press = s == "hold"
    box(L, 250, 1060, 830, 1440, ((170, 178, 200) if press else (205, 212, 228)) + (255,), 40, (RED if press else WHITE) + (255,), 7 if press else 5)
    dx = (q - .5) * 200
    xs = [420, 540, 660] if s == "drag3" else [540]
    for x in xs:
        r = (40 if s == "drag3" else 46) + (6 * math.sin(T * 14) if press else 0)
        box(L, x + dx - r, 1250 - r, x + dx + r, 1250 + r, ((RED if press else BLUE)) + (255,), int(r))
    if press:
        label(L, "press... hold... drag", 540, 1115, 40, RED, "mm", F_BLACK)
        put(L, emoji("face-with-spiral-eyes", 120), 940, 1150, scale=1 + .06 * math.sin(T * 7))


def desktop(L, ph, u, T, sc, prev):
    s = ph["state"]
    if s in ("drag3", "hold", "dragopts"): return _drag3(L, ph, u, T, sc)
    if s == "settings":
        box(L, 60, 560, 1020, 1320, (24, 27, 44, 255), 34, (150, 156, 190, 255), 5)
        for i, c in enumerate((RED, YELLOW, GREEN)): box(L, 95 + i * 50, 590, 125 + i * 50, 620, c + (255,), 15)
        label(L, ph["title"], 540, 606, 46, WHITE, "mm", F_BLACK)
        tg = ph.get("toggle"); rh = 150 if tg else 125
        for i, r in enumerate(ph["rows"]):
            yy = 730 + i * rh; hot = i == ph["tap"] and u > .8
            box(L, 95, yy - rh / 2 + 10, 985, yy + rh / 2 - 10, (((YELLOW if hot else CARD) if not tg else (CARD2 if i == ph["tap"] else CARD)) + (255,)), 22)
            if r and tg:
                im = text(r, F_BOLD, 38, 640, WHITE, WHITE, align="left"); put(L, im, 135 + im.width / 2, yy)
            elif r: label(L, r, 135, yy, 52, INK if hot else WHITE)
            else: bar(L, 135, yy, 220 + (i * 97) % 200)
            if tg:
                on = (i == ph["tap"] and u > .8) if ph.get("turn_on") else not (i == ph["tap"] and u > .8)
                box(L, 830, yy - 32, 950, yy + 32, ((BLUE if on else (90, 94, 120))) + (255,), 32)
                kx = 918 if on else 862; box(L, kx - 24, yy - 24, kx + 24, yy + 24, WHITE + (255,), 24)
        ring(L, 890 if tg else 820, 730 + ph["tap"] * rh, u, .8); return
    if s in ("start", "clean"):
        box(L, 110, 540, 970, 1380, (30, 34, 52, 250), 34, (150, 156, 190, 255), 4)
        label(L, "Pinned", 160, 610, 44, WHITE, f=F_BLACK)
        ics = ["globe-with-meridians", "file-folder", "gear", "camera", "calendar", "musical-note", "memo", "envelope"]
        for i, n in enumerate(ics): put(L, emoji(n, 96), 215 + (i % 4) * 215, 720 + (i // 4) * 150)
        label(L, "Recommended", 160, 1000, 44, WHITE, f=F_BLACK)
        fade = ease_in_out((u - .3) / .6) if s == "clean" else 0
        for i in range(3):
            yy = 1090 + i * 95; a = 255
            box(L, 160, yy - 38, 920, yy + 38, (CARD2[0], CARD2[1], CARD2[2], a), 18)
            put(L, emoji("shopping-bags", 64), 210, yy, alpha=1 - fade, scale=1 + (.1 * math.sin(T * 8 + i) if s == "start" else 0))
            if fade > 0: put(L, emoji("page-facing-up", 64), 210, yy, alpha=fade)
            box(L, 260, yy - 11, 260 + 300 + i * 80, yy + 11, (90, 96, 130, a), 11)
        if s == "clean" and u > .9: put(L, badge("check"), 880, 1000, scale=ease_out_back(clamp((u - .9) / .4)) or .01)
        return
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
def _macscreen(L, ph, u, T, sc, x0, y0, x1, y1):
    s = ph["state"]; apps = sc.get("apps", ["Notes", "Music", "Photo Editor"]); k = sc.get("stuck", len(apps) - 1)
    box(L, x0 + 14, y0 + 14, x1 - 14, y1 - 14, (70, 110, 180, 255), 14)
    box(L, x0 + 14, y0 + 14, x1 - 14, y0 + 62, (225, 230, 240, 255), 10)
    box(L, x0 + 36, y0 + 24, x0 + 64, y0 + 52, (40, 44, 60, 255), 14)   # menu dot (no logo)
    gone = s == "gone" and u > .7
    if not gone:
        a = 1.0 if s != "gone" else 1 - clamp((u - .45) / .25)
        if a > 0:
            box(L, 190, 650, 890, 1000, (246, 248, 252, int(255 * a)), 18); box(L, 190, 650, 890, 700, (200, 206, 220, int(255 * a)), 18)
            for i, c in enumerate((RED, YELLOW, GREEN)): box(L, 212 + i * 36, 664, 236 + i * 36, 688, c + (int(255 * a),), 12)
            label(L, apps[k] + (" (Not Responding)" if s in ("forcequit",) else ""), 330, 676, 30, (60, 64, 80, int(255 * a)))
            for i in range(4): box(L, 230, 740 + i * 60, 230 + [520, 380, 600, 300][i], 762 + i * 60, (190, 196, 212, int(255 * a)), 11)
            # spinning wait wheel
            wh = Image.new("RGBA", (120, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(wh)
            cols = [(255, 70, 70), (255, 170, 40), (250, 230, 60), (60, 210, 110), (60, 150, 255), (150, 90, 240)]
            for i, c in enumerate(cols): d.pieslice([0, 0, 119, 119], i * 60, i * 60 + 60, fill=c + (255,))
            wh = wh.rotate(-T * 400 % 360)
            put(L, wh, 640, 900, alpha=a)
    else:
        put(L, badge("check"), 540, 820, scale=ease_out_back(clamp((u - .7) / .4)) or .01)
    if s == "forcequit" or (s == "gone" and u < .7):
        im = Image.new("RGBA", (600, 470), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 599, 469], 26, fill=(36, 40, 58, 255), outline=WHITE + (255,), width=4)
        d.text((300, 50), "Force Quit", font=font(F_BLACK, 44), fill=WHITE, anchor="mm")
        for i, nm in enumerate(apps):
            yy = 120 + i * 70; on = i == k and (s == "gone" or u > .6)
            if on: d.rounded_rectangle([24, yy - 30, 575, yy + 30], 12, fill=BLUE + (255,))
            d.text((50, yy), nm, font=font(F_BOLD, 38), fill=WHITE, anchor="lm")
        btn = s == "gone"
        d.rounded_rectangle([330, 385, 575, 450], 18, fill=(YELLOW if btn else (90, 96, 130)) + (255,))
        d.text((452, 418), "Force Quit", font=font(F_BLACK, 34), fill=INK if btn else WHITE, anchor="mm")
        e = ease_out_back(clamp(u / .3)) if s == "forcequit" else 1
        put(L, im, 540, 800, scale=.8 + .2 * e)
        if s == "forcequit": ring(L, 540 + (300 - 300) - 120, 800 - 235 + 120 + k * 70, u, .6)
        if s == "gone": ring(L, 540 + 152, 800 - 235 + 418, u, .3)
    if s == "applemenu":
        e = ease_out_cubic(clamp(u / .3)); im = Image.new("RGBA", (420, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 419, 329], 18, fill=(246, 248, 252, 255))
        for i in range(4):
            yy = 45 + i * 80
            if i == 2:
                if u > .8: d.rounded_rectangle([10, yy - 32, 409, yy + 32], 12, fill=BLUE + (255,))
                d.text((30, yy), "Force Quit...", font=font(F_BOLD, 38), fill=(255, 255, 255) if u > .8 else INK, anchor="lm")
            else: d.rounded_rectangle([30, yy - 11, 30 + [240, 180, 0, 260][i], yy + 11], 11, fill=(170, 176, 195, 255))
        put(L, im, x0 + 30 + 210, y0 + 62 + 165 * e, alpha=e); ring(L, x0 + 200, y0 + 62 + 205, u, .8)


def _finder(L, ph, u, T, sc, x0, y0, x1, y1):
    """Mac Finder with hidden files (sc: files=[..], hidden=[..]): hidden | press | shown | rehide"""
    s = ph["state"]
    box(L, x0 + 14, y0 + 14, x1 - 14, y1 - 14, (70, 110, 180, 255), 14)
    box(L, x0 + 14, y0 + 14, x1 - 14, y0 + 62, (225, 230, 240, 255), 10)
    box(L, x0 + 36, y0 + 24, x0 + 64, y0 + 52, (40, 44, 60, 255), 14)
    wx0, wy0, wx1, wy1 = 150, 640, 930, 1030
    box(L, wx0, wy0, wx1, wy1, (246, 248, 252, 255), 18); box(L, wx0, wy0, wx1, wy0 + 50, (200, 206, 220, 255), 18)
    for i, c in enumerate((RED, YELLOW, GREEN)): box(L, wx0 + 22 + i * 36, wy0 + 13, wx0 + 46 + i * 36, wy0 + 37, c + (255,), 12)
    files = sc.get("files", ["Documents", "Downloads", "Music"]); hid = sc.get("hidden", [".config", ".zshrc"])
    if s == "shown": vis = ease_out_cubic(clamp((u - .1) / .5))
    elif s == "rehide": vis = 1 - ease_in_out(clamp((u - .6) / .5))
    else: vis = 0
    items = [(n, False) for n in files] + [(n, True) for n in hid]
    order = sorted(items, key=lambda x: x[0].lstrip(".").lower())
    k = 0
    for n, h in order:
        if h and vis <= .02: continue
        gx = wx0 + 150 + (k % 3) * 240; gy = wy0 + 112 + (k // 3) * 158
        a = vis * .55 if h else 1
        ic = "file-folder" if not n.startswith(".") or n == ".config" else "page-facing-up"
        put(L, emoji(ic, 110), gx, gy, alpha=a, scale=(.6 + .4 * vis) if h else 1)
        label(L, n, gx, gy + 76, 38, (40, 44, 60, int(255 * (a if h else 1))), "mm", F_BOLD)
        k += 1
    if s in ("hidden", "press"):
        for i in range(2):
            q = (T * .7 + i / 2) % 1
            label(L, "?", 560 + 50 * i, 1000 - 70 * q, 70, (40, 44, 60, int(255 * (1 - q))), "mm", F_BLACK)
    if s == "shown" and u > .7: put(L, emoji("eyes", 90), 880, 595, scale=ease_out_back(clamp((u - .7) / .4)) or .01)


def keys(L, ph, u, T, sc, prev):
    s = ph["state"]; ks = sc["keys"]
    x0, y0, x1, y1 = 90, 540, 990, 1060
    if sc.get("mac"):
        box(L, x0, y0, x1, y1, (4, 5, 10, 255), 26, (160, 166, 195, 255), 10)
        box(L, 470, y1, 610, y1 + 50, (160, 166, 195, 255), 6); box(L, 380, y1 + 44, 700, y1 + 66, (160, 166, 195, 255), 10)
        if sc.get("finder"):
            _finder(L, ph, u, T, sc, x0, y0, x1, y1)
            s = "press" if s in ("press", "rehide") else ("held" if s == "shown" else "idle")
            n = len(ks); kw = 260; gap = 60; tot = n * kw + (n - 1) * gap; kx0 = 540 - tot / 2; ky = 1290
            box(L, 40, ky - 150, 1040, ky + 150, (30, 34, 52, 255), 34, (90, 96, 130, 255), 4)
            for i, k in enumerate(ks):
                on = s == "held" and u < .6 or (s == "press" and u > .25 + i * .3)
                dn = 8 if on else 0; bx = kx0 + i * (kw + gap)
                box(L, bx, ky - 90 + dn, bx + kw, ky + 90 + dn, ((YELLOW if on else (205, 212, 228))) + (255,), 26)
                label(L, k, bx + kw / 2, ky + dn, 46 if len(k) > 4 else 64 if len(k) > 1 else 110, INK, "mm", F_BLACK)
                if on and i < n - 1: label(L, "+", bx + kw + gap / 2, ky, 60, YELLOW, "mm", F_BLACK)
            return
        _macscreen(L, ph, u, T, sc, x0, y0, x1, y1)
        if s in ("applemenu",): return
        s = "press" if s == "press" else "idle"
        n = len(ks); kw = 210 if n > 3 else 260; gap = 22; tot = n * kw + (n - 1) * gap; kx0 = 540 - tot / 2; ky = 1290
        box(L, 40, ky - 150, 1040, ky + 150, (30, 34, 52, 255), 34, (90, 96, 130, 255), 4)
        for i, k in enumerate(ks):
            on = s == "press" and u > .25 + i * .45; dn = 8 if on else 0; bx = kx0 + i * (kw + gap)
            box(L, bx, ky - 90 + dn, bx + kw, ky + 90 + dn, ((YELLOW if on else (205, 212, 228))) + (255,), 26)
            label(L, k, bx + kw / 2, ky + dn, 64 if len(k) < 4 else (50 if len(k) < 7 else 42), INK, "mm", F_BLACK)
            if s == "press" and i < n - 1 and on: label(L, "+", bx + kw + gap / 2, ky - 120, 60, YELLOW, "mm", F_BLACK)
        return
    box(L, x0, y0, x1, y1, (4, 5, 10, 255), 26, (160, 166, 195, 255), 10)
    box(L, 470, y1, 610, y1 + 50, (160, 166, 195, 255), 6); box(L, 380, y1 + 44, 700, y1 + 66, (160, 166, 195, 255), 10)
    if s in ("noisy", "download", "captions") or (s == "press" and sc.get("captions")):
        _captions(L, ph, u, T, sc, x0, y0, x1, y1)
        if s != "press": return
        n = len(ks); kw = 260; gap = 22; tot = n * kw + (n - 1) * gap; kx0 = 540 - tot / 2; ky = 1290
        box(L, 40, ky - 150, 1040, ky + 150, (30, 34, 52, 255), 34, (90, 96, 130, 255), 4)
        for i, k in enumerate(ks):
            on = u > .25 + i * .45; dn = 8 if on else 0; bx = kx0 + i * (kw + gap)
            box(L, bx, ky - 90 + dn, bx + kw, ky + 90 + dn, ((YELLOW if on else (205, 212, 228))) + (255,), 26)
            label(L, k, bx + kw / 2, ky + dn, 64 if len(k) < 4 else 54, INK, "mm", F_BLACK)
            if i < n - 1 and on: label(L, "+", bx + kw + gap / 2, ky - 120, 60, YELLOW, "mm", F_BLACK)
        return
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


# ---------- giftcard (redeem a gift card with the phone camera) ----------
def _gcard(L, cx, cy, sc=1.0, code_col=None, a=1.0):
    w, h = 560 * sc, 340 * sc
    box(L, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, (240, 180, 60, int(255 * a)), int(30 * sc), WHITE + (int(255 * a),), 4)
    put(L, emoji("wrapped-gift", int(130 * sc)), cx - w / 2 + 100 * sc, cy - h / 2 + 95 * sc, alpha=a)
    for j in range(4):
        x = cx - w / 2 + 50 * sc + j * 120 * sc
        box(L, x, cy + h / 2 - 95 * sc, x + 100 * sc, cy + h / 2 - 45 * sc, ((code_col or (60, 50, 30)) + (int(230 * a),)), int(12 * sc))

def giftcard(L, ph, u, T, sc, prev):
    s = ph["state"]; cx, cy, w, h = 540, 1030, 620, 900
    if s == "code":
        _gcard(L, 540 + 8 * math.sin(T * 3), 760, 1.0)
        box(L, 120, 1040, 960, 1160, (246, 248, 252, 255), 30)
        typed = "XXXX XXXX X"[: int(u * 6) % 12]
        label(L, typed + ("|" if int(T * 3) % 2 else ""), 160, 1100, 60, INK, f=F_BOLD)
        if u > 1.4: put(L, badge_icon("x", 120, RED), 900, 1100, scale=1 + .1 * math.sin(T * 10))
        label(L, "16 digits...", 540, 1260, 54, MUTED, "mm", F_BLACK)
        return
    _phone(L, cx, cy, w, h)
    xl, xr, top = cx - w / 2 + 40, cx + w / 2 - 40, cy - h / 2 + 90
    if s == "account":
        label(L, "App Store", xl, top + 50, 50, WHITE, f=F_BLACK)
        hot = u > .7
        box(L, xr - 90, top + 5, xr, top + 95, ((YELLOW if hot else CARD2) + (255,)), 45)
        put(L, emoji("bust-in-silhouette", 60), xr - 45, top + 50)
        for i in range(5): box(L, xl, top + 170 + i * 130, xr, top + 270 + i * 130, CARD + (255,), 22)
        ring(L, xr - 45, top + 50, u, .7); return
    if s == "redeem":
        label(L, "Account", xl, top + 50, 50, WHITE, f=F_BLACK)
        rows = ["", "", ph.get("label", ""), ""]
        for i, r in enumerate(rows):
            yy = top + 200 + i * 135; hot = bool(r) and u > .8
            box(L, xl, yy - 55, xr, yy + 55, ((YELLOW if hot else CARD) + (255,)), 22)
            if r: label(L, r, xl + 30, yy, 46, INK if hot else WHITE, f=F_BLACK)
            else: bar(L, xl + 30, yy, 160 + i * 40)
        ring(L, xr - 80, top + 200 + 2 * 135, u, .8); return
    if s in ("camera", "done"):
        box(L, xl - 10, top - 20, xr + 10, cy + h / 2 - 40, (8, 9, 14, 255), 40)
        ok = s == "done" or u > 1.3
        _gcard(L, cx, cy - 80, .85, GREEN if ok else None)
        for (x, y, dx, dy) in ((xl + 20, top + 120, 1, 1), (xr - 20, top + 120, -1, 1), (xl + 20, cy + 170, 1, -1), (xr - 20, cy + 170, -1, -1)):
            d = ImageDraw.Draw(L); c = (GREEN if ok else YELLOW) + (255,)
            d.line([(x, y), (x + 70 * dx, y)], fill=c, width=10); d.line([(x, y), (x, y + 70 * dy)], fill=c, width=10)
        if not ok:
            yy = top + 140 + (cy + 150 - top - 140) * (0.5 + 0.5 * math.sin(T * 4))
            box(L, xl + 30, yy - 4, xr - 30, yy + 4, (255, 80, 80, 220), 4)
        by = cy + 300
        if s == "done":
            hot = u > .5
            box(L, xl + 40, by - 60, xr - 40, by + 60, ((YELLOW if hot else CYAN) + (255,)), 30)
            label(L, "Redeem", cx, by, 52, INK, "mm", F_BLACK); ring(L, xr - 120, by, u, .5)
            if u > 1.0: put(L, badge("check"), cx, cy - 80, scale=ease_out_back(clamp((u - 1.0) / .4)) or .01)
        else:
            put(L, emoji("camera", 110), cx, by, scale=1 + .06 * math.sin(T * 6))


# ---------- mail (mute a group thread on a phone) ----------
def mail(L, ph, u, T, sc, prev):
    s = ph["state"]; cx, cy, w, h = 540, 1030, 640, 900
    _phone(L, cx, cy, w, h, RED if s == "pile" else None)
    xl, xr, top = cx - w / 2 + 34, cx + w / 2 - 34, cy - h / 2 + 90
    label(L, "Inbox", xl + 10, top + 40, 48, WHITE, f=F_BLACK)
    subj = sc["subject"]
    if s == "search":
        box(L, xl, top + 110, xr, top + 200, (246, 248, 252, 255), 45)
        q = ph.get("query", "is:muted"); c = q[: int(clamp((u - .2) / 1.0) * len(q))]
        label(L, c + ("|" if int(T * 3) % 2 else ""), xl + 40, top + 155, 46, INK, f=F_BOLD)
        if u > 1.4:
            box(L, xl, top + 240, xr, top + 380, CARD2 + (255,), 24)
            label(L, subj, xl + 30, top + 290, 40, WHITE, f=F_BLACK); bar(L, xl + 30, top + 340, 260)
        return
    n = 1 + min(6, int(u * 3.2)) if s == "pile" else 7
    gone = ease_in_out((u - .2) / .5) if s == "muted" else 0
    for i in range(4):
        yy = top + 130 + i * 150
        thread = i == 0
        dx = 0; a = int(255 * (1 - gone)) if thread else 255
        if a < 8: continue
        hl = thread and s in ("hold", "menu")
        box(L, xl + dx, yy, xr + dx, yy + 130, ((CARD2 if not hl else (60, 70, 120)) + (a,)), 24, (YELLOW + (255,)) if hl else None, 5)
        if thread:
            label(L, subj, xl + 30 + dx, yy + 45, 40, WHITE + (a,), f=F_BLACK)
            label(L, "Re: Re: Re:", xl + 30 + dx, yy + 95, 34, MUTED + (a,), f=F_SEMI)
            box(L, xr - 110 + dx, yy + 25, xr - 20 + dx, yy + 85, RED + (a,), 30)
            label(L, str(n), xr - 65 + dx, yy + 55, 38, WHITE + (a,), "mm", F_BLACK)
        else:
            bar(L, xl + 30, yy + 45, 240 + i * 40); bar(L, xl + 30, yy + 95, 180)
    if s == "pile":
        for i in range(n - 1):
            v = clamp((u * 3.2 - i - 1) / 1.0)
            if 0 < v < 1: put(L, emoji("envelope", 110), xr - 60, top + 40 - 200 * (1 - v), alpha=1 - v * .7)
    if s == "hold": ring(L, xl + 200, top + 195, u, .9)
    if s == "menu":
        hot = u > .5
        box(L, xr - 80, top + 5, xr, top + 75, ((YELLOW if hot else CARD2) + (255,)), 20)
        label(L, "...", xr - 40, top + 30, 50, INK if hot else WHITE, "mm", F_BLACK)
        ring(L, xr - 40, top + 40, u, .5)
        if u > .75:
            e = ease_out_back(clamp((u - .75) / .3))
            box(L, xr - 380, top + 90, xr, top + 90 + 360 * e, (28, 32, 48, 255), 24, WHITE + (255,), 3)
            if e > .9:
                for j in range(3):
                    yy = top + 150 + j * 105; it = j == 1; hot2 = it and u > 1.6
                    if it:
                        box(L, xr - 360, yy - 45, xr - 20, yy + 45, ((YELLOW if hot2 else CARD) + (255,)), 18)
                        label(L, ph.get("menu", ""), xr - 330, yy, 46, INK if hot2 else WHITE, f=F_BLACK)
                    else: bar(L, xr - 330, yy, 180)
                ring(L, xr - 100, top + 255, u, 1.6)
    if s == "muted":
        ay = cy + h / 2 - 140
        box(L, xl, ay - 60, xr, ay + 60, CARD + (255,), 24, GREEN + (255,), 4)
        label(L, "Archive", xl + 30, ay, 44, GREEN, f=F_BLACK)
        for i in range(3):
            v = ((u - .9) * .8 + i / 3) % 1
            if u > .9: put(L, emoji("envelope", 80), xr - 80 - i * 10, top + 130 + (ay - top - 130) * ease_in_out(v), alpha=min(1, 4 * (1 - v)))
        if u > 1.0: put(L, emoji("muted-speaker", 150), cx, top + 330, scale=ease_out_back(clamp((u - 1.0) / .4)) or .01)


# ---------- photos (photo library with duplicates on a phone) ----------
def photos(L, ph, u, T, sc, prev):
    cx, top, w, h = 540, 520, 640, 900
    box(L, cx - w / 2, top, cx + w / 2, top + h, (14, 15, 24, 255), 70, (150, 156, 190, 255), 8)
    box(L, cx - 70, top + 26, cx + 70, top + 60, (0, 0, 0, 255), 17)
    pics = sc.get("pics", ["christmas-tree", "snowman", "wrapped-gift", "dog-face", "christmas-tree", "house", "sun", "christmas-tree", "cookie"])
    dup = [i for i, n in enumerate(pics) if n == pics[0]]
    sz = 180; gx = cx - sz - 10; gy = top + 140
    for i, n in enumerate(pics):
        x = gx + (i % 3) * (sz + 10); y = gy + (i // 3) * (sz + 10)
        box(L, x - sz / 2, y, x + sz / 2, y + sz, (40, 60, 90, 255) if n != pics[0] else (30, 90, 60, 255), 12)
        k = 1 + (.06 * math.sin(T * 8 + i) if i in dup else 0)
        put(L, emoji(n, 130), x, y + sz / 2, scale=k)
        if i in dup:
            a = int(200 + 55 * math.sin(T * 8)); box(L, x - sz / 2, y, x + sz / 2, y + sz, None, 12, RED + (a,), 8)
            if u > .3 + .25 * dup.index(i): label(L, "x%d" % len(dup), x + sz / 2 - 18, y + 28, 36, WHITE, "rm", F_BLACK)


# ---------- typing (phone keyboard; clicky vs quiet) ----------
def _cursorpad(L, ph, u, T, sc):
    """Space-bar trackpad: typo | trackpad | fixed. sc: message (with typo), fixed, typo (wrong word), at (char index to park cursor)."""
    s = ph["state"]; cx, top, w, h = 540, 520, 640, 900
    box(L, cx - w / 2, top, cx + w / 2, top + h, (14, 15, 24, 255), 70, (150, 156, 190, 255), 8)
    box(L, cx - 70, top + 26, cx + 70, top + 60, (0, 0, 0, 255), 17)
    msg = sc["fixed"] if s == "fixed" else sc["message"]; f = font(F_SEMI, 42)
    bx0 = cx - w / 2 + 40; tx = bx0 + 30; ty = top + 175
    box(L, bx0, top + 120, cx + w / 2 - 40, top + 230, (40, 44, 64, 255), 30)
    bad = sc["typo"]; i0 = msg.find(bad) if s != "fixed" else -1
    if i0 >= 0:   # red wavy-ish underline + pulse on the typo
        x0 = tx + f.getlength(msg[:i0]); x1 = x0 + f.getlength(bad)
        box(L, x0 - 6, ty - 30, x1 + 6, ty + 30, RED + (int(90 + 60 * math.sin(T * 8)),), 10)
    label(L, msg, tx, ty, 42, WHITE, f=F_SEMI)
    # cursor position
    end = len(msg); at = sc.get("at", end)
    if s == "typo": pos = end
    elif s == "trackpad": pos = end + (at - end) * ease_in_out(clamp((u - .5) / 1.3))
    else: pos = sc.get("fixed_at", at + 1)
    pos_i = int(round(pos)); cxp = tx + f.getlength(msg[:pos_i]) + 2
    if s == "trackpad" or int(T * 3) % 2: ImageDraw.Draw(L).line([(cxp, ty - 28), (cxp, ty + 28)], fill=BLUE + (255,), width=6)
    # keyboard (labels vanish in trackpad mode)
    pad = s == "trackpad" and u > .35
    rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]; kw, kh = 54, 84; ky0 = top + 420
    if pad: box(L, cx - w / 2 + 20, ky0 - 20, cx + w / 2 - 20, ky0 + 4 * (kh + 16) + 10, (60, 64, 84, 255), 20)
    for r, row in enumerate(rows):
        x = cx - (len(row) * (kw + 6)) / 2; yy = ky0 + r * (kh + 16)
        for ch in row:
            box(L, x, yy, x + kw, yy + kh, ((84, 88, 110) if pad else (70, 74, 100)) + (255,), 10)
            if not pad: label(L, ch, x + kw / 2, yy + kh / 2, 30, WHITE, "mm", F_BOLD)
            x += kw + 6
    sy = ky0 + 3 * (kh + 16)
    hot = s == "trackpad"
    box(L, cx - 180, sy, cx + 180, sy + kh, ((YELLOW if hot and not pad else (84, 88, 110) if pad else (70, 74, 100))) + (255,), 10)
    if not pad: label(L, "space", cx, sy + kh / 2, 30, INK if hot else WHITE, "mm", F_BOLD)
    if s == "typo":   # fat finger misses the tiny word
        k = int(u / 1.1) % 3; xm = (tx + f.getlength(msg[:i0]) if i0 >= 0 else cx)
        ring(L, xm + (-60, 90, 10)[k], ty + 70, u % 1.1, .45)
        put(L, emoji("face-with-rolling-eyes", 140), 880, 1300, scale=1 + .06 * math.sin(T * 6))
    if s == "trackpad":
        if u < .35: ring(L, cx, sy + kh / 2, u + .35, .7)
        else:   # finger dot drags left across the pad
            q = ease_in_out(clamp((u - .5) / 1.3)); fx = cx + 120 - 300 * q; fy = sy - 120 - 40 * math.sin(math.pi * q)
            box(L, fx - 48, fy - 48, fx + 48, fy + 48, (255, 255, 255, 170), 48, WHITE + (255,), 5)
            for j in range(1, 4): box(L, fx + j * 34 - 10, fy - 10, fx + j * 34 + 10, fy + 10, (255, 255, 255, 90 - j * 25), 10)
    if s == "fixed" and u > .4: put(L, badge("check"), 880, 1300, scale=ease_out_back(clamp((u - .4) / .4)) or .01)


def typing(L, ph, u, T, sc, prev):
    if ph["state"] in ("typo", "trackpad", "fixed"): return _cursorpad(L, ph, u, T, sc)
    s = ph["state"]; cx, top, w, h = 540, 520, 640, 900
    box(L, cx - w / 2, top, cx + w / 2, top + h, (14, 15, 24, 255), 70, (150, 156, 190, 255), 8)
    box(L, cx - 70, top + 26, cx + 70, top + 60, (0, 0, 0, 255), 17)
    msg = sc.get("message", "Running late, see you at 7!")
    n = int((T * 9) % (len(msg) + 8)); vis = msg[:min(n, len(msg))]
    box(L, cx - w / 2 + 40, top + 120, cx + w / 2 - 40, top + 230, (40, 44, 64, 255), 30)
    label(L, vis + ("|" if int(T * 3) % 2 else ""), cx - w / 2 + 70, top + 175, 36, WHITE, f=F_SEMI)
    rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]; kw, kh = 54, 84; ky0 = top + 420
    hot = int(T * 9) % 26
    k = 0
    for r, row in enumerate(rows):
        x = cx - (len(row) * (kw + 6)) / 2
        for c, ch in enumerate(row):
            on = k == hot; yy = ky0 + r * (kh + 16)
            box(L, x, yy, x + kw, yy + kh, ((YELLOW if on else (70, 74, 100))) + (255,), 10)
            label(L, ch, x + kw / 2, yy + kh / 2, 30, INK if on else WHITE, "mm", F_BOLD)
            if on and s == "clicky":
                label(L, "click", x + kw / 2, yy - 34, 34, YELLOW, "mm", F_BLACK)
            x += kw + 6; k += 1
    box(L, cx - 180, ky0 + 3 * (kh + 16), cx + 180, ky0 + 3 * (kh + 16) + kh, (70, 74, 100, 255), 10)
    if s == "clicky":
        put(L, emoji("speaker-high-volume", 170), 905, 640, scale=1 + .12 * math.sin(T * 18))
        put(L, emoji("speaker-high-volume", 120), 170, 1250, scale=1 + .12 * math.sin(T * 18 + 1))
    else:
        put(L, emoji("muted-speaker", 170), 905, 640, scale=ease_out_back(clamp(u / .4)) or .01)
        if u > .6: put(L, badge("check"), 170, 1250, scale=ease_out_back(clamp((u - .6) / .4)) or .01)


# ---------- sheet: line break inside a cell ----------
def _linesheet(L, ph, u, T, sc):
    data = sc["data"]; s = ph["state"]; x0, x1 = 60, 1020; y0 = 520; rh = 100; cw = [210, 430, 320]
    tgt = sc.get("target", 0); grow = ease_in_out(clamp((u - .2) / .5)) if s == "split" else 0
    hs = [rh + (rh * .8 * grow if i == tgt else 0) for i in range(len(data))]
    box(L, x0, y0, x1, y0 + rh + sum(hs), (246, 248, 252, 255), 22)
    box(L, x0, y0, x1, y0 + rh, (30, 120, 80, 255), 22)
    for c, hd in enumerate(sc.get("header", ["Name", "Address", "Phone"])): label(L, hd, x0 + 24 + sum(cw[:c]), y0 + rh / 2, 44)
    ax0 = x0 + cw[0]; ax1 = ax0 + cw[1]; y = y0 + rh
    for i, r in enumerate(data):
        hh = hs[i]; d = ImageDraw.Draw(L)
        d.line([(ax0, y), (ax0, y + hh)], fill=(205, 212, 225, 255), width=2); d.line([(ax1, y), (ax1, y + hh)], fill=(205, 212, 225, 255), width=2)
        label(L, r[0], x0 + 24, y + hh / 2, 42, INK, f=F_SEMI); label(L, r[2], ax1 + 24, y + hh / 2, 42, INK, f=F_SEMI)
        a, _, b = r[1].partition("|")
        if i == tgt and (s == "split" and u > .35):
            label(L, a, ax0 + 20, y + hh / 2 - 42, 40, INK, f=F_SEMI); label(L, b, ax0 + 20, y + hh / 2 + 42, 40, INK, f=F_SEMI)
        else:
            full = (a + " " + b).strip() if b else a
            im = Image.new("RGBA", (cw[1] - 24, int(hh)), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((0, hh / 2), full, font=font(F_SEMI, 40), fill=INK + (255,), anchor="lm")
            L.alpha_composite(im, (int(ax0 + 18), int(y)))
            if i == tgt and s in ("edit", "combo"):
                cxp = ax0 + 18 + ImageDraw.Draw(im).textlength(a, font=font(F_SEMI, 40)) + 4
                if int(T * 3) % 2: d.line([(cxp, y + 22), (cxp, y + hh - 22)], fill=BLUE + (255,), width=5)
        if i == tgt:
            col = RED + (int(200 + 55 * math.sin(T * 8)),) if s == "cramped" else ((30, 120, 80, 255))
            box(L, ax0 + 2, y + 2, ax1 - 2, y + hh - 2, (255, 255, 255, 0), 6, col, 8)
        d.line([(x0 + 10, y + hh), (x1 - 10, y + hh)], fill=(205, 212, 225, 255), width=2)
        y += hh
    ty = y0 + rh * (tgt + 1)
    if s == "cramped": put(L, emoji("face-with-spiral-eyes", 150), 880, y + 170, scale=1 + .06 * math.sin(T * 7))
    if s == "edit": ring(L, ax0 + 210, ty + rh / 2, u, .5); ring(L, ax0 + 210, ty + rh / 2, u, 1.0)
    if s == "combo":
        ks = ph.get("combo", ["Alt", "Enter"]); kw = 280; gap = 120; tot = len(ks) * kw + gap; kx0 = 540 - tot / 2; ky = y + 220
        for i, k in enumerate(ks):
            on = u > .25 + i * .45; dn = 8 if on else 0; bx = kx0 + i * (kw + gap)
            box(L, bx, ky - 90 + dn, bx + kw, ky + 90 + dn, (YELLOW if on else (205, 212, 228)) + (255,), 26)
            label(L, k, bx + kw / 2, ky + dn, 72, INK, "mm", F_BLACK)
            if i == 0 and on: label(L, "+", bx + kw + gap / 2, ky, 90, YELLOW, "mm", F_BLACK)
    if s == "split" and u > .9: put(L, badge("check"), 900, y + 150, scale=ease_out_back(clamp((u - .9) / .4)) or .01)


# ---------- keys: Windows live captions ----------
def _captions(L, ph, u, T, sc, x0, y0, x1, y1):
    s = ph["state"]
    box(L, x0 + 14, y0 + 14, x1 - 14, y1 - 14, (40, 90, 170, 255), 14)
    vx0, vy0, vx1, vy1 = 170, 690, 910, 1010
    box(L, vx0, vy0, vx1, vy1, (10, 12, 20, 255), 16); box(L, vx0, vy0, vx1, vy0 + 40, (200, 206, 220, 255), 16)
    put(L, emoji("cooking", 170), 540, 840, scale=1 + .04 * math.sin(T * 5))
    pw = (vx1 - vx0 - 60) * ((T * .05) % 1); box(L, vx0 + 30, vy1 - 34, vx1 - 30, vy1 - 22, (90, 96, 130, 255), 6); box(L, vx0 + 30, vy1 - 34, vx0 + 30 + max(12, pw), vy1 - 22, RED + (255,), 6)
    if s in ("noisy", "press"):
        for i in range(3):
            q = (T * .8 + i / 3) % 1
            label(L, "?", 760 + 40 * i, 800 - 90 * q, 70, (255, 255, 255, int(255 * (1 - q))), "mm", F_BLACK)
        put(L, emoji("muted-speaker", 110), 310, 800)
    if s == "download":
        e = ease_out_back(clamp(u / .3)); im = Image.new("RGBA", (560, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 559, 299], 24, fill=(36, 40, 58, 255), outline=WHITE + (255,), width=4)
        d.text((280, 50), "Live captions", font=font(F_BLACK, 42), fill=WHITE, anchor="mm")
        for i in range(2): d.rounded_rectangle([140, 105 + i * 50, 140 + [340, 260][i], 127 + i * 50], 11, fill=(120, 126, 150, 255))
        pr = clamp((u - .4) / 1.6); d.rounded_rectangle([40, 230, 520, 256], 13, fill=(70, 74, 100, 255)); d.rounded_rectangle([40, 230, 40 + max(26, 480 * pr), 256], 13, fill=GREEN + (255,))
        put(L, im, 540, 850, scale=.7 + .3 * e)
        put(L, emoji("inbox-tray", 110), 330, 795, scale=.7 + .3 * e)
    if s == "captions":
        cap = sc.get("caption", "Now preheat the oven to three fifty.")
        n = int(clamp((u - .2) / 1.6) * len(cap)) if u < 4 else len(cap)
        box(L, x0 + 14, y0 + 14, x1 - 14, y0 + 140, (0, 0, 0, 240), 14)
        label(L, cap[:n], x0 + 50, y0 + 77, 40, WHITE, f=F_BOLD)
        put(L, emoji("speaker-high-volume", 100), 310, 800, scale=1 + .1 * math.sin(T * 12))


# ---------- battery (phone charging; limit at 80%) ----------
def battery(L, ph, u, T, sc, prev):
    """states: full (charges to 100%, every night) | limit (stops at sc limit, default 80) """
    s = ph["state"]; cx, cy, w, h = 540, 1000, 560, 860
    _phone(L, cx, cy, w, h, None)
    lim = sc.get("limit", 80)
    if s == "full": pct = min(100, 40 + int(u * 30))
    else: pct = min(lim, 40 + int(u * 30))
    bx0, by0, bx1, by1 = cx - 130, cy - 250, cx + 130, cy + 230
    box(L, cx - 50, by0 - 40, cx + 50, by0 + 4, (205, 212, 228, 255), 10)
    box(L, bx0, by0, bx1, by1, (30, 34, 52, 255), 30, (205, 212, 228, 255), 10)
    fh = (by1 - by0 - 28) * pct / 100; col = GREEN if s == "limit" else YELLOW
    box(L, bx0 + 14, by1 - 14 - fh, bx1 - 14, by1 - 14, col + (255,), 20)
    if s == "limit":   # limit line
        ly = by1 - 14 - (by1 - by0 - 28) * lim / 100
        d = ImageDraw.Draw(L)
        for xx in range(int(bx0) - 40, int(bx1) + 40, 30): d.line([(xx, ly), (xx + 16, ly)], fill=WHITE + (255,), width=6)
    label(L, "%d%%" % pct, cx, by1 + 90, 84, WHITE, "mm", F_BLACK)
    if s == "full" or pct < lim: put(L, emoji("high-voltage", 120), cx, (by0 + by1) / 2, scale=1 + .08 * math.sin(T * 10))
    if s == "full": put(L, emoji("crescent-moon", 110), cx + 330, cy - 340, scale=1 + .05 * math.sin(T * 4))
    if s == "limit" and pct >= lim: put(L, badge("check"), cx + 300, cy - 250, scale=ease_out_back(clamp((u - (lim - 40) / 30) / .4)) or .01)


# ---------- webmail (Gmail-style inbox in a browser: mark everything read) ----------
def webmail(L, ph, u, T, sc, prev):
    """sc: unread (sample count str); states: pile | search(query) | select | link(link) | read"""
    s = ph["state"]; x0, y0, x1, y1 = 40, 520, 1040, 1420
    box(L, x0, y0, x1, y1, (246, 248, 252, 255), 30, (150, 156, 190, 255), 5)
    box(L, x0, y0, x1, y0 + 60, (205, 212, 228, 255), 30)
    for i, c in enumerate((RED, YELLOW, GREEN)): box(L, x0 + 30 + i * 44, y0 + 18, x0 + 56 + i * 44, y0 + 44, c + (255,), 13)
    # search bar
    box(L, x0 + 30, y0 + 85, x1 - 30, y0 + 175, (228, 233, 245, 255), 45)
    q = ph.get("query", "is:unread")
    if s == "search": shown = q[: int(clamp((u - .2) / .9) * len(q))] + ("|" if int(T * 3) % 2 else "")
    elif s in ("select", "link", "read"): shown = q
    else: shown = ""
    label(L, shown, x0 + 80, y0 + 130, 44, INK, f=F_BOLD)
    if not shown: label(L, "Search mail", x0 + 80, y0 + 130, 42, (140, 146, 170), f=F_SEMI)
    # toolbar: checkbox + mark-read icon
    ty = y0 + 230; checked = s in ("link", "read") or (s == "select" and u > .6)
    box(L, x0 + 40, ty - 26, x0 + 92, ty + 26, ((BLUE if checked else (255, 255, 255)) + (255,)), 8, (90, 96, 130, 255), 4)
    if checked: label(L, "✓", x0 + 66, ty, 40, WHITE, "mm", F_BLACK)
    if s == "select": ring(L, x0 + 66, ty, u, .6)
    if checked:
        hot = s == "read" and u > .5
        box(L, x0 + 130, ty - 34, x0 + 210, ty + 34, ((YELLOW if hot else (228, 233, 245)) + (255,)), 14)
        put(L, emoji("envelope", 56), x0 + 170, ty)
        if s == "read": ring(L, x0 + 170, ty, u, .5)
    # unread counter
    cnt = sc.get("unread", "2,481"); done = s == "read" and u > .8
    box(L, x1 - 300, ty - 32, x1 - 40, ty + 32, ((GREEN if done else RED) + (255,)), 32)
    label(L, ("0" if done else cnt) + " unread", x1 - 170, ty, 34, WHITE, "mm", F_BLACK)
    ly = ty + 60
    if s in ("link", "read"):
        box(L, x0 + 30, ly, x1 - 30, ly + 80, (220, 232, 255, 255), 14)
        lk = ph.get("link", "Select all conversations that match this search")
        hot = s == "link" and u > .9
        im = text(lk, F_BOLD, 32, 900, BLUE if not hot else (20, 60, 200), BLUE); put(L, im, 540, ly + 40)
        if s == "link": ring(L, 760, ly + 40, u, .9)
        ly += 100
    n = 6
    for i in range(n):
        yy = ly + i * 100
        if yy + 90 > y1 - 10: break
        sel = checked; bold = not done
        box(L, x0 + 20, yy, x1 - 20, yy + 88, ((210, 225, 255) if sel else ((255, 255, 255) if bold else (236, 239, 246))) + (255,), 10)
        box(L, x0 + 46, yy + 28, x0 + 78, yy + 60, ((BLUE if sel else (255, 255, 255)) + (255,)), 6, (90, 96, 130, 255), 3)
        c = (20, 22, 34) if bold else (150, 156, 175)
        box(L, x0 + 110, yy + 32, x0 + 110 + 180 + (i * 53) % 90, yy + 56, c + (255,), 12)
        box(L, x0 + 410, yy + 34, x0 + 410 + 330 + (i * 71) % 180, yy + 54, ((90, 96, 130) if bold else (190, 196, 212)) + (255,), 10)
    if s == "pile":
        for i in range(4):
            v = ((u * .9) + i / 4) % 1
            put(L, emoji("envelope", 110), 380 + i * 110, y1 + 60 - 120 * v, alpha=min(1, 3 * (1 - v)) * min(1, 4 * v))
    if done: put(L, badge("check"), 900, y1 - 120, scale=ease_out_back(clamp((u - .8) / .4)) or .01)


# ---------- texts (phone Messages list; spam from unknown numbers gets screened out) ----------
def texts(L, ph, u, T, sc, prev):
    """sc: known=[[name, preview],..], spam=[[sender, preview],..] (sample data)
    states: spam (spam texts pile on top, red) | screened (spam slides into an 'Unknown Senders' box, known stay)"""
    s = ph["state"]; cx, cy, w, h = 540, 1010, 660, 900
    _phone(L, cx, cy, w, h, RED if s == "spam" else None)
    xl, xr, top = cx - w / 2 + 30, cx + w / 2 - 30, cy - h / 2 + 90
    label(L, "Messages", xl + 10, top + 40, 50, WHITE, f=F_BLACK)
    known = sc.get("known", [["Mom", "Dinner at 6?"], ["Alex", "See you there!"]])
    spam = sc.get("spam", [["+1 (555) 013-2291", "Your package is on hold..."], ["+1 (555) 019-7740", "Toll payment overdue..."], ["+1 (555) 017-4432", "You won a $500 gift card!"]])
    rh = 128; y = top + 110
    go = ease_in_out(clamp((u - .3) / .7)) if s == "screened" else 0
    nsp = len(spam) if s != "spam" else min(len(spam), 1 + int(u * 2.2))
    rows = [(True, r) for r in spam[:nsp]] + [(False, r) for r in known]
    for i, (isspam, (nm, pv)) in enumerate(rows):
        if isspam:
            a = int(255 * (1 - go)); dx = 420 * go
            if a < 8: continue
            fill = (120, 40, 56) if s == "spam" else (60, 40, 56)
            box(L, xl + dx, y, xr + dx, y + rh - 14, fill + (a,), 22, (RED + (a,)) if s == "spam" else None, 4)
            label(L, nm, xl + 30 + dx, y + 38, 36, WHITE + (a,), f=F_BLACK)
            label(L, pv, xl + 30 + dx, y + 84, 30, (255, 200, 205, a), f=F_SEMI)
            if s == "spam": put(L, emoji("warning", 64), xr - 50 + dx, y + 40, alpha=a / 255, scale=1 + .08 * math.sin(T * 9 + i))
            y += rh * (1 - go) if s == "screened" else rh
        else:
            box(L, xl, y, xr, y + rh - 14, CARD2 + (255,), 22, (GREEN + (255,)) if s == "screened" and u > 1.0 else None, 4)
            label(L, nm, xl + 30, y + 38, 38, WHITE, f=F_BLACK)
            label(L, pv, xl + 30, y + 84, 30, MUTED, f=F_SEMI)
            y += rh
    if s == "screened":
        by = cy + h / 2 - 150
        box(L, xl, by - 62, xr, by + 62, CARD + (255,), 24, YELLOW + (255,), 4)
        label(L, "Unknown Senders", xl + 30, by, 42, YELLOW, f=F_BLACK)
        cnt = int(len(spam) * clamp((u - .6) / .6))
        if cnt: box(L, xr - 110, by - 34, xr - 30, by + 34, RED + (255,), 34); label(L, str(cnt), xr - 70, by, 38, WHITE, "mm", F_BLACK)
        if u > 1.2: put(L, badge("check"), cx + 360, top + 200, scale=ease_out_back(clamp((u - 1.2) / .4)) or .01)


# ---------- tv: muffled dialogue vs Amplify sound mode ----------
def _tvdialog(L, ph, u, T, sc):
    s = ph["state"]; x0, y0, x1, y1 = 50, 540, 1030, 1120
    clear = s == "clear" or (s == "setting" and u > 1.0)
    box(L, x0, y0, x1, y1, (4, 5, 10, 255), 26, (160, 166, 195, 255), 10)
    for x in (260, 820): box(L, x - 60, y1, x + 60, y1 + 34, (160, 166, 195, 255), 10)
    box(L, x0 + 14, y0 + 14, x1 - 14, y1 - 14, (40, 46, 80, 255), 16)
    put(L, emoji("bust-in-silhouette", 220), 250, y1 - 150); put(L, emoji("bust-in-silhouette", 220).transpose(Image.FLIP_LEFT_RIGHT), 830, y1 - 150)
    # explosion / music in the background: loud when muffled, small when clear
    k = 1.0 if not clear else .45
    put(L, emoji("collision", int(200 * k) + 1), 540, y0 + 170, scale=1 + .1 * math.sin(T * 14), alpha=1 if not clear else .6)
    line = sc.get("line", "Where were you?!")
    if clear:
        e = ease_out_back(clamp((u - (1.0 if s == "setting" else 0)) / .4)) if s in ("setting", "clear") else 1
        im = text(line, F_BLACK, 64, 700, INK, INK)
        bw, bh = im.width + 70, im.height + 50
        box(L, 540 - bw / 2, y0 + 300 - bh / 2, 540 + bw / 2, y0 + 300 + bh / 2, (255, 255, 255, 255), 34)
        put(L, im, 540, y0 + 300, scale=max(.01, e))
    else:
        box(L, 380, y0 + 260, 700, y0 + 340, (255, 255, 255, 120), 30)
        label(L, "mmh... mm?", 540, y0 + 300, 36, (60, 60, 80, 150), "mm", F_SEMI)
        put(L, emoji("ear", 110), x1 - 90, y0 + 90, scale=1 + .06 * math.sin(T * 6))
    if s == "setting":
        e = ease_out_cubic(u / .3); yy = 1210 + 60 * (1 - e)
        box(L, 50, yy, 1030, yy + 230, CARD + (255,), 34, YELLOW + (255,), 5)
        label(L, ph.get("brand", ""), 95, yy + 62, 44, YELLOW, f=F_BLACK); label(L, ph.get("name", ""), 95, yy + 150, 58, WHITE, f=F_BLACK)
        v = ph.get("value_on", "Amplify") if u > 1.0 else ph.get("value_off", "Standard")
        box(L, 700, yy + 105, 985, yy + 195, (GREEN if u > 1.0 else CARD2) + (255,), 45); label(L, v, 842, yy + 150, 48, INK if u > 1.0 else WHITE, "mm", F_BLACK); ring(L, 940, yy + 160, u, 1.0)
    if s == "clear" and u > .5: put(L, badge("check"), 940, y0 - 30, scale=ease_out_back(clamp((u - .5) / .4)) or .01)


# ---------- sheet: fill a column with weekday dates ----------
def _weeksheet(L, ph, u, T, sc):
    import datetime as _dt
    s = ph["state"]; x0, x1 = 90, 990; y0 = 520; rh = 92; n = sc.get("nrows", 8); cw = [420, 300]
    d0 = _dt.date.fromisoformat(sc.get("start", "2027-01-01"))
    alld = [d0 + _dt.timedelta(days=i) for i in range(n)]
    wk = []; d = d0
    while len(wk) < n:
        if d.weekday() < 5: wk.append(d)
        d += _dt.timedelta(days=1)
    if s == "one": shown = alld[:1]
    elif s == "drag": shown = alld[:1 + int(clamp((u - .3) / 1.0) * (n - 1))]
    elif s == "options": shown = alld
    else: shown = wk
    box(L, x0, y0, x1, y0 + rh * (n + 1), (246, 248, 252, 255), 22)
    box(L, x0, y0, x1, y0 + rh, (30, 120, 80, 255), 22)
    for c, hd in enumerate(["Date", "Day"]): label(L, hd, x0 + 30 + sum(cw[:c]), y0 + rh / 2, 46)
    dr = ImageDraw.Draw(L)
    for i in range(n):
        y = y0 + rh * (i + 1)
        if i < len(shown):
            dd = shown[i]; wkend = dd.weekday() >= 5
            if wkend and s in ("drag", "options"): box(L, x0 + 6, y + 4, x1 - 6, y + rh - 4, RED + (int(170 + 60 * math.sin(T * 8)),), 10)
            elif s == "weekdays" and u > .3: box(L, x0 + 6, y + 4, x1 - 6, y + rh - 4, GREEN + (70,), 10)
            col = WHITE if wkend and s in ("drag", "options") else INK
            label(L, "%d/%d/%d" % (dd.month, dd.day, dd.year), x0 + 30, y + rh / 2, 44, col, f=F_SEMI)
            label(L, dd.strftime("%a"), x0 + 30 + cw[0], y + rh / 2, 44, col, f=F_SEMI)
        dr.line([(x0 + 10, y + rh), (x1 - 10, y + rh)], fill=(205, 212, 225, 255), width=2)
    # selection + fill handle
    k = max(1, len(shown)); sy1 = y0 + rh * (k + 1)
    box(L, x0 + 2, y0 + rh + 2, x0 + cw[0] + 2, sy1 - 2, None, 6, (30, 120, 80, 255), 7)
    box(L, x0 + cw[0] - 14, sy1 - 16, x0 + cw[0] + 14, sy1 + 12, (30, 120, 80, 255), 4)
    if s == "one": ring(L, x0 + cw[0], y0 + rh * 2, u, .6)
    if s == "drag": put(L, emoji("backhand-index-pointing-up", 110), x0 + cw[0] + 40, sy1 + 60)
    if s == "options":
        bx, by = x0 + cw[0] + 60, y0 + rh * (n + 1) + 40
        hot = u > .4
        box(L, bx - 50, by - 40, bx + 50, by + 40, ((YELLOW if hot else (228, 233, 245)) + (255,)), 12, (90, 96, 130, 255), 3)
        label(L, "▾", bx, by, 44, INK, "mm", F_BLACK); ring(L, bx, by, u, .4)
        if u > .6:
            e = ease_out_back(clamp((u - .6) / .3)); items = ph.get("items", ["Copy Cells", "Fill Series", "", "Fill Days", "Fill Weekdays", ""])
            mx0, mx1, my0 = 380, 1000, 700; mh = 96
            box(L, mx0, my0, mx1, my0 + (len(items) * mh + 30) * e, (28, 32, 48, 252), 24, WHITE + (255,), 4)
            if e > .9:
                for j, it in enumerate(items):
                    yy = my0 + 15 + j * mh + mh / 2; tgt = it == ph.get("pick", "Fill Weekdays"); on = tgt and u > 1.4
                    if tgt: box(L, mx0 + 14, yy - 40, mx1 - 14, yy + 40, ((YELLOW if on else CARD) + (255,)), 16)
                    if it: label(L, it, mx0 + 50, yy, 46, INK if on else WHITE, f=F_BLACK if tgt else F_SEMI)
                    else: bar(L, mx0 + 50, yy, 220)
                    if tgt: ring(L, mx1 - 120, yy, u, 1.4)
    if s == "weekdays" and u > .8: put(L, badge("check"), 900, y0 + rh * (n + 1) + 110, scale=ease_out_back(clamp((u - .8) / .4)) or .01)


_sheet_orig = sheet
def sheet(L, ph, u, T, sc, prev):
    if sc.get("weekdays"): return _weeksheet(L, ph, u, T, sc)
    return _sheet_orig(L, ph, u, T, sc, prev)

_tv_orig = tv
def tv(L, ph, u, T, sc, prev):
    if sc.get("dialog"): return _tvdialog(L, ph, u, T, sc)
    return _tv_orig(L, ph, u, T, sc, prev)


KINDS = {"texts": texts, "battery": battery, "webmail": webmail, "typing": typing, "photos": photos, "sheet": sheet, "search": search, "share": share, "transfer": transfer, "desktop": desktop, "tv": tv,
         "keys": keys, "chat": chat, "giftcard": giftcard, "mail": mail}


def demo(kind, phases, starts=None, dur=None, **sc):
    fn = KINDS[kind]; st = list(starts or [i * 2.5 for i in range(len(phases))]); st[0] = 0.0
    dur = dur or st[-1] + 2.5
    def f(L, t, d, T):
        k = max(i for i in range(len(st)) if t >= st[i]); u = t - st[k]
        fn(L, phases[k], u, T, sc, phases[k - 1] if k else None)
        h = text(phases[k]["headline"], F_BLACK, phases[k].get("size", 104), 1000, WHITE, YELLOW)
        put(L, h, W / 2, 330, scale=1 + .08 * math.exp(-u * 9))
    return (dur, f)


# ---------- findmy (phone battery dying -> last location pin) ----------
def findmy(L, ph, u, T, sc, prev):
    """states: dying (battery drains to 1%, screen dims) | pin (map with phone pin + location ping)"""
    s = ph["state"]; cx, cy, w, h = 540, 1000, 560, 860
    if s == "dying":
        pct = max(1, 9 - int(u * 4))
        _phone(L, cx, cy, w, h, RED)
        dim = int(150 * clamp((u - 1.4) / 1.2))
        bx0, by0, bx1, by1 = cx - 150, cy - 70, cx + 120, cy + 70
        box(L, bx0, by0, bx1, by1, (30, 34, 52, 255), 22, (205, 212, 228, 255), 8)
        box(L, bx1 + 4, cy - 28, bx1 + 30, cy + 28, (205, 212, 228, 255), 8)
        fw = (bx1 - bx0 - 24) * pct / 100 + 10
        box(L, bx0 + 12, by0 + 12, bx0 + 12 + fw, by1 - 12, RED + (int(190 + 60 * math.sin(T * 10)),), 10)
        label(L, "%d%%" % pct, cx, cy + 170, 84, RED, "mm", F_BLACK)
        put(L, emoji("red-question-mark", 120), cx + 300, cy - 330, scale=1 + .08 * math.sin(T * 6))
        if dim: box(L, cx - w / 2 + 10, cy - h / 2 + 10, cx + w / 2 - 10, cy + h / 2 - 10, (0, 0, 0, dim), 50)
        return
    # map
    x0, y0, x1, y1 = 90, 560, 990, 1420
    box(L, x0, y0, x1, y1, (214, 230, 214, 255), 40, (150, 156, 190, 255), 6)
    d = ImageDraw.Draw(L)
    for yy in (700, 900, 1150, 1330): d.line([(x0 + 20, yy), (x1 - 20, yy - 40)], fill=(255, 255, 255, 255), width=22)
    for xx in (280, 560, 830): d.line([(xx, y0 + 20), (xx + 50, y1 - 20)], fill=(255, 255, 255, 255), width=22)
    box(L, 620, 960, 780, 1080, (150, 200, 240, 255), 30)
    px, py = 470, 1010
    for k in range(3):
        q = ((T * .8) + k / 3) % 1; r = 40 + 170 * q
        box(L, px - r, py - r, px + r, py + r, None, int(r), BLUE + (int(220 * (1 - q)),), 8)
    e = ease_out_back(clamp(u / .4)) if prev and prev.get("state") != "pin" else 1
    put(L, emoji("mobile-phone", 110), px, py - 20, scale=max(.05, e))
    put(L, emoji("round-pushpin", 120), px + 40, py - 130, scale=max(.05, e))
    if u > .8: put(L, badge("check"), 900, 640, scale=ease_out_back(clamp((u - .8) / .4)) or .01)


# ---------- desktop: Windows sign-in with too many startup apps ----------
def _boot(L, ph, u, T, sc):
    """states: boot (apps keep popping open at sign-in, spinner) | ready (only a couple, check)"""
    s = ph["state"]
    box(L, 60, 540, 1020, 1300, (34, 70, 140, 255), 34, (150, 156, 190, 255), 6)
    box(L, 60, 1230, 1020, 1300, (24, 27, 44, 255), 0)
    for i in range(6): box(L, 330 + i * 75, 1243, 382 + i * 75, 1287, (90, 96, 130, 255), 10)
    apps = sc.get("apps", ["speech-balloon", "musical-note", "cloud", "video-game", "envelope", "shopping-bags", "camera", "spiral-calendar"])
    if s == "boot":
        pos = [(110, 600), (420, 620), (600, 700), (180, 800), (470, 860), (250, 680), (560, 600)]
        n = min(len(apps), len(pos), 3 + int(u * 2.5))
        for i in range(n):
            wx, wy = pos[i]
            e = 1 if i < 3 else ease_out_back(clamp((u - (i - 2) / 2.5) / .25))
            im = Image.new("RGBA", (380, 280), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
            dd.rounded_rectangle([0, 0, 379, 279], 22, fill=(246, 248, 252, 255), outline=(60, 66, 90, 255), width=4)
            dd.rounded_rectangle([0, 0, 379, 50], 22, fill=(205, 212, 228, 255))
            put(L, im, wx + 190, wy + 140, scale=max(.05, e))
            if e > .6: put(L, emoji(apps[i], 100), wx + 190, wy + 165, scale=e)
        # spinner
        for k in range(8):
            a = (T * 6 + k * math.pi / 4); r = 14
            xx = 900 + 50 * math.cos(a); yy = 1150 + 50 * math.sin(a)
            box(L, xx - r, yy - r, xx + r, yy + r, WHITE + (int(60 + 24 * k),), r)
        put(L, emoji("hourglass-not-done", 110), 160, 1150, scale=1 + .06 * math.sin(T * 7))
        return
    for i, a in enumerate(sc.get("keep", ["envelope"])):
        put(L, emoji(a, 110), 220 + i * 160, 700)
    put(L, emoji("rocket", 170), 700, 930, scale=1 + .05 * math.sin(T * 6))
    if u > .5: put(L, badge("check"), 880, 660, scale=ease_out_back(clamp((u - .5) / .4)) or .01)

_desktop_orig = desktop
def desktop(L, ph, u, T, sc, prev):
    if ph["state"] in ("boot", "ready"): return _boot(L, ph, u, T, sc)
    return _desktop_orig(L, ph, u, T, sc, prev)


# ---------- sheet: in-cell dropdown (Google Sheets) ----------
def _dropsheet(L, ph, u, T, sc):
    """sc: dropdown=true, data=[[task, typed status],..], items=[..], colors; states: messy | insert | panel | chips"""
    s = ph["state"]; data = sc["data"]; n = len(data); items = sc.get("items", ["Not started", "In progress", "Done"])
    cols = [(225, 228, 235), (255, 224, 150), (180, 236, 196)]
    x0, x1 = 60, 1020; y0 = 560; rh = 104; cw = 560
    box(L, x0, y0, x1, y0 + rh * (n + 1), (246, 248, 252, 255), 22)
    box(L, x0, y0, x1, y0 + rh, (30, 120, 80, 255), 22)
    for c, hd in enumerate(sc.get("header", ["2027 goal", "Status"])): label(L, hd, x0 + 30 + c * cw, y0 + rh / 2, 46)
    dr = ImageDraw.Draw(L)
    pick = sc.get("picks", [2, 1, 0, 1])
    for i, (task, typed) in enumerate(data):
        y = y0 + rh * (i + 1)
        label(L, task, x0 + 30, y + rh / 2, 42, INK, f=F_SEMI)
        if s in ("messy", "insert", "panel"):
            if s == "messy": box(L, x0 + cw + 6, y + 6, x1 - 6, y + rh - 6, RED + (int(110 + 60 * math.sin(T * 8 + i)),), 10)
            if s != "messy": box(L, x0 + cw + 4, y + 4, x1 - 4, y + rh - 4, BLUE + (60,), 6)
            label(L, typed, x0 + cw + 30, y + rh / 2, 42, INK, f=F_SEMI)
        else:
            p = pick[i % len(pick)]; e = ease_out_back(clamp((u - .2 - i * .15) / .3))
            if e > 0:
                im = Image.new("RGBA", (330, 70), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
                dd.rounded_rectangle([0, 0, 329, 69], 35, fill=cols[p % 3] + (255,))
                dd.text((24, 35), items[p], font=font(F_BOLD, 36), fill=INK, anchor="lm")
                dd.polygon([(282, 28), (306, 28), (294, 44)], fill=INK)
                put(L, im, x0 + cw + 24 + 165, y + rh / 2, scale=max(.05, e))
        dr.line([(x0 + 10, y + rh), (x1 - 10, y + rh)], fill=(205, 212, 225, 255), width=2)
    dr.line([(x0 + cw, y0 + rh), (x0 + cw, y0 + rh * (n + 1))], fill=(205, 212, 225, 255), width=2)
    by = y0 + rh * (n + 1)
    if s == "messy": put(L, emoji("face-with-rolling-eyes", 140), 880, by + 130, scale=1 + .06 * math.sin(T * 6))
    if s == "insert":
        box(L, x0, 440, x1, 520, (246, 248, 252, 255), 18)
        for j, m in enumerate(["", "", "", "Insert", ""]):
            mx = x0 + 40 + j * 185
            if m: box(L, mx - 14, 450, mx + 160, 510, ((YELLOW if u > .5 else (228, 233, 245)) + (255,)), 12); label(L, m, mx, 480, 40, INK, f=F_BOLD)
            else: box(L, mx, 470, mx + 110, 490, (180, 186, 205, 255), 10)
        ring(L, x0 + 40 + 3 * 185 + 70, 480, u, .5)
        if u > .7:
            e = ease_out_cubic(clamp((u - .7) / .3)); mx0, mx1, my0 = 560, 1000, 525; mh = 92
            rows = ["", "", "Dropdown", ""]
            box(L, mx0, my0, mx1, my0 + (len(rows) * mh + 24) * e, (28, 32, 48, 252), 22, WHITE + (255,), 4)
            if e > .9:
                for j, r in enumerate(rows):
                    yy = my0 + 12 + j * mh + mh / 2; hot = r and u > 1.4
                    if r: box(L, mx0 + 12, yy - 38, mx1 - 12, yy + 38, ((YELLOW if hot else CARD) + (255,)), 14); label(L, r, mx0 + 40, yy, 44, INK if hot else WHITE, f=F_BLACK)
                    else: bar(L, mx0 + 40, yy, 200)
                ring(L, mx1 - 90, my0 + 12 + 2 * mh + mh / 2, u, 1.4)
    if s == "panel":
        e = ease_out_cubic(clamp(u / .35)); px0 = 120 + 900 * (1 - e)
        box(L, px0, 520, px0 + 900, 1420, (28, 32, 48, 252), 30, WHITE + (255,), 4)
        label(L, "Data validation rules", px0 + 40, 590, 46, WHITE, f=F_BLACK)
        label(L, "Dropdown", px0 + 40, 680, 40, (170, 176, 200), f=F_BOLD)
        k = min(len(items), int(clamp((u - .4) / 1.6) * (len(items) + .99)))
        for j in range(len(items)):
            yy = 780 + j * 115
            box(L, px0 + 40, yy - 44, px0 + 860, yy + 44, (246, 248, 252, 255), 16)
            box(L, px0 + 66, yy - 20, px0 + 106, yy + 20, cols[j % 3] + (255,), 20)
            if j < k: label(L, items[j], px0 + 130, yy, 42, INK, f=F_SEMI)
        ay = 780 + len(items) * 115
        label(L, "Add another item", px0 + 40, ay, 40, BLUE, f=F_BOLD)
        dn = u > 2.2
        box(L, px0 + 640, 1300, px0 + 860, 1380, ((YELLOW if dn else BLUE) + (255,)), 22); label(L, "Done", px0 + 750, 1340, 44, INK if dn else WHITE, "mm", F_BLACK)
        ring(L, px0 + 750, 1340, u, 2.2)
    if s == "chips":
        if u > .9: ring(L, x0 + cw + 318, y0 + rh * 1.5, u, 1.1)
        if u > 1.3: put(L, badge("check"), 900, by + 130, scale=ease_out_back(clamp((u - 1.3) / .4)) or .01)

_sheet_orig2 = sheet
def sheet(L, ph, u, T, sc, prev):
    if sc.get("dropdown"): return _dropsheet(L, ph, u, T, sc)
    return _sheet_orig2(L, ph, u, T, sc, prev)

KINDS.update({"findmy": findmy, "desktop": desktop, "sheet": sheet})


# ---------- aod (iPhone Always On display: locked screen stays lit) ----------
def aod(L, ph, u, T, sc, prev):
    """sc: time="11:42"; states: on (locked phone on a nightstand, dim screen still glowing) | off (screen goes fully dark)"""
    s = ph["state"]; cx, cy, w, h = 540, 1010, 520, 820
    box(L, 60, cy + h / 2 - 40, 1020, cy + h / 2 + 60, (92, 64, 44, 255), 20)          # nightstand
    put(L, emoji("crescent-moon", 120), 900, 600, scale=1 + .05 * math.sin(T * 3))
    lit = 1.0 if s == "on" else 1 - ease_in_out(clamp((u - .5) / .6))
    _phone(L, cx, cy, w, h, (YELLOW if s == "on" else None))
    sx0, sy0, sx1, sy1 = cx - w / 2 + 14, cy - h / 2 + 14, cx + w / 2 - 14, cy + h / 2 - 14
    if lit > .01:
        a = int(255 * lit)
        box(L, sx0, sy0, sx1, sy1, (70, 46, 120, int(200 * lit)), 46)                 # dimmed wallpaper
        box(L, sx0, sy0 + (sy1 - sy0) * .55, sx1, sy1, (40, 70, 130, int(170 * lit)), 46)
        label(L, sc.get("day", "Saturday, January 2"), cx, cy - 230, 34, (230, 230, 240, a), "mm", F_BOLD)
        label(L, sc.get("time", "11:42"), cx, cy - 130, 150, (245, 245, 250, a), "mm", F_BLACK)
        for i in range(2):
            box(L, sx0 + 40, cy + 120 + i * 120, sx1 - 40, cy + 220 + i * 120, (255, 255, 255, int(60 * lit)), 24)
            bar(L, sx0 + 80, cy + 170 + i * 120, 220)
        if s == "on":
            for k in range(3):   # glow pulses lighting up the dark room
                q = ((T * .6) + k / 3) % 1; r = 300 + 160 * q
                box(L, cx - r, cy - r * 1.25, cx + r, cy + r * 1.25, None, int(r), YELLOW + (int(70 * (1 - q)),), 6)
            put(L, emoji("face-with-rolling-eyes", 120), 180, 600, scale=1 + .06 * math.sin(T * 6))
    if s == "off" and u > 1.1:
        put(L, emoji("sleeping-face", 130), 180, 600, scale=ease_out_back(clamp((u - 1.1) / .4)) or .01)
        put(L, badge("check"), cx, cy, scale=ease_out_back(clamp((u - 1.3) / .4)) or .01)


# ---------- sheet: days-until countdown with DAYS(end, start) ----------
def _countsheet(L, ph, u, T, sc):
    """sc: countdown=true, data=[[event, date, days]], formula; states: dates | formula | fill"""
    s = ph["state"]; data = sc["data"]; n = len(data); rh = 110; x0, x1 = 40, 1040; y0 = 640; cw = [400, 330, 270]
    box(L, x0, y0, x1, y0 + rh * (n + 1), (246, 248, 252, 255), 22)
    box(L, x0, y0, x1, y0 + rh, (30, 120, 80, 255), 22)
    xs = [x0, x0 + cw[0], x0 + cw[0] + cw[1]]
    for c, hd in enumerate(sc.get("header", ["Event", "Date", "Days left"])): label(L, hd, xs[c] + 26, y0 + rh / 2, 44)
    dr = ImageDraw.Draw(L)
    for i, (ev, dt, days) in enumerate(data):
        y = y0 + rh * (i + 1)
        label(L, ev, xs[0] + 26, y + rh / 2, 40, INK, f=F_SEMI); label(L, dt, xs[1] + 26, y + rh / 2, 40, INK, f=F_SEMI)
        if s == "dates":
            label(L, "?", xs[2] + cw[2] / 2, y + rh / 2, 60, RED + (int(170 + 80 * math.sin(T * 6 + i)),), "mm", F_BLACK)
        elif s == "formula":
            if i == 0:
                box(L, xs[2] + 4, y + 4, x1 - 4, y + rh - 4, BLUE + (70,), 6)
                if u > 1.6: label(L, days, xs[2] + cw[2] - 30, y + rh / 2, 46, INK, "rm", F_BLACK)
        else:
            e = clamp((u - .3 - i * .35) / .3)
            if i == 0 or e > 0: label(L, days, xs[2] + cw[2] - 30, y + rh / 2, 46, (INK[0], INK[1], INK[2], int(255 * (1 if i == 0 else e))), "rm", F_BLACK)
            if i > 0 and 0 < e < 1: box(L, xs[2] + 4, y + 4, x1 - 4, y + rh - 4, GREEN + (80,), 6)
        dr.line([(x0 + 10, y + rh), (x1 - 10, y + rh)], fill=(205, 212, 225, 255), width=2)
    for xx in xs[1:]: dr.line([(xx, y0 + rh), (xx, y0 + rh * (n + 1))], fill=(205, 212, 225, 255), width=2)
    by = y0 + rh * (n + 1)
    if s == "formula":
        f = sc.get("formula", "=DAYS(B2, TODAY())"); k = int(len(f) * clamp(u / 1.3))
        box(L, x0, 500, x1, 590, (28, 32, 48, 252), 18, WHITE + (255,), 3)
        label(L, "fx", x0 + 30, 545, 40, (170, 176, 200), f=F_BOLD)
        label(L, f[:k] + ("|" if int(T * 3) % 2 and k < len(f) else ""), x0 + 110, 545, 48, YELLOW, f=F_BLACK)
    if s == "fill":
        hx = x1 - 20; hy = y0 + rh * 2 + rh * (n - 1) * clamp((u - .2) / 1.2)
        box(L, hx - 16, hy - 16, hx + 16, hy + 16, BLUE + (255,), 4)
        if u < 1.6: cursor(L, hx + 6, hy + 6)
        if u > 1.8: put(L, badge("check"), 900, by + 130, scale=ease_out_back(clamp((u - 1.8) / .4)) or .01)
    if s == "dates": put(L, emoji("spiral-calendar", 140), 880, by + 130, scale=1 + .06 * math.sin(T * 6))

_sheet_orig3 = sheet
def sheet(L, ph, u, T, sc, prev):
    if sc.get("countdown"): return _countsheet(L, ph, u, T, sc)
    return _sheet_orig3(L, ph, u, T, sc, prev)


# ---------- keys: lock a Mac instantly (Control-Command-Q) ----------
def _maclock(L, ph, u, T, sc, x0, y0, x1, y1):
    """sc: mac=true, lock=true; states: away (open windows, you walk off, someone peeks) | press | locked"""
    s = ph["state"]
    locked = s == "locked"
    box(L, x0 + 14, y0 + 14, x1 - 14, y1 - 14, (70, 110, 180, 255), 14)
    if not locked:
        box(L, x0 + 14, y0 + 14, x1 - 14, y0 + 62, (225, 230, 240, 255), 10)
        box(L, x0 + 36, y0 + 24, x0 + 64, y0 + 52, (40, 44, 60, 255), 14)
        for i, (wx, wy) in enumerate(((150, 640), (430, 720))):
            box(L, wx, wy, wx + 480, wy + 290, (246, 248, 252, 255), 16); box(L, wx, wy, wx + 480, wy + 44, (200, 206, 220, 255), 16)
            for j in range(3): box(L, wx + 30, wy + 80 + j * 60, wx + 30 + [380, 260, 330][j], wy + 102 + j * 60, (190, 196, 212, 255), 11)
        put(L, emoji(sc.get("doc", "envelope"), 100), 840, 770)
        if s == "away":
            put(L, emoji("person-walking", 150), 940 - 220 * clamp(u / 1.6), 1250)
            if u > .9: put(L, emoji("eyes", 120), 160, 1000, scale=ease_out_back(clamp((u - .9) / .4)) or .01)
    else:
        e = ease_out_cubic(clamp(u / .4))
        box(L, x0 + 14, y0 + 14, x1 - 14, y1 - 14, (30, 44, 80, int(255 * e)), 14)
        put(L, emoji("bust-in-silhouette", 150), 540, 740, alpha=e)
        box(L, 360, 860, 720, 930, (255, 255, 255, int(90 * e)), 35); label(L, "Enter Password", 540, 895, 34, (230, 232, 240, int(255 * e)), "mm", F_BOLD)
        if u > .6: put(L, emoji("locked", 110), 860, 640, scale=ease_out_back(clamp((u - .6) / .4)) or .01)
        if u > 1.0: put(L, badge("check"), 220, 640, scale=ease_out_back(clamp((u - 1.0) / .4)) or .01)

_keys_orig = keys
def keys(L, ph, u, T, sc, prev):
    if not sc.get("lock"): return _keys_orig(L, ph, u, T, sc, prev)
    s = ph["state"]; ks = sc["keys"]; x0, y0, x1, y1 = 90, 540, 990, 1060
    box(L, x0, y0, x1, y1, (4, 5, 10, 255), 26, (160, 166, 195, 255), 10)
    box(L, 470, y1, 610, y1 + 50, (160, 166, 195, 255), 6); box(L, 380, y1 + 44, 700, y1 + 66, (160, 166, 195, 255), 10)
    _maclock(L, ph, u, T, sc, x0, y0, x1, y1)
    if s == "away": return
    n = len(ks); kw = 260; gap = 22; tot = n * kw + (n - 1) * gap; kx0 = 540 - tot / 2; ky = 1290
    box(L, 40, ky - 150, 1040, ky + 150, (30, 34, 52, 255), 34, (90, 96, 130, 255), 4)
    for i, k in enumerate(ks):
        on = (s == "press" and u > .25 + i * .45) or (s == "locked" and u < .5)
        dn = 8 if on else 0; bx = kx0 + i * (kw + gap)
        box(L, bx, ky - 90 + dn, bx + kw, ky + 90 + dn, ((YELLOW if on else (205, 212, 228))) + (255,), 26)
        label(L, k, bx + kw / 2, ky + dn, 64 if len(k) < 4 else (46 if len(k) < 7 else 40), INK, "mm", F_BLACK)
        if s == "press" and i < n - 1 and on: label(L, "+", bx + kw + gap / 2, ky - 120, 60, YELLOW, "mm", F_BLACK)

KINDS.update({"aod": aod, "sheet": sheet, "keys": keys})


# ---------- streamer (TV home screen: trailer autoplays -> settings -> still banner) ----------
def streamer(L, ph, u, T, sc, prev):
    """sc: none needed. states: autoplay (banner trailer playing loud) | menu(title, rows, tap) (TV settings list,
    focus moves to the tapped row) | toggles(rows) (rows switch On -> Off one by one) | still (banner is a still image, quiet)"""
    s = ph["state"]; x0, y0, x1, y1 = 40, 560, 1040, 1160
    box(L, x0, y0, x1, y1, (4, 5, 10, 255), 26, (160, 166, 195, 255), 10)
    for x in (260, 820): box(L, x - 60, y1, x + 60, y1 + 34, (160, 166, 195, 255), 10)
    ix0, iy0, ix1, iy1 = x0 + 14, y0 + 14, x1 - 14, y1 - 14
    box(L, ix0, iy0, ix1, iy1, (18, 22, 40, 255), 16)
    if s in ("autoplay", "still"):
        play = s == "autoplay"
        bx0, by0, bx1, by1 = ix0 + 24, iy0 + 24, ix1 - 24, iy0 + 330
        hue = (T * .8) % 1 if play else .15
        col = (int(120 + 100 * math.sin(6.28 * hue)), int(60 + 50 * math.sin(6.28 * hue + 2)), int(150 + 80 * math.sin(6.28 * hue + 4)))
        box(L, bx0, by0, bx1, by1, col + (255,), 18)
        if play:
            put(L, emoji("collision", 170), 330 + 60 * math.sin(T * 5), by0 + 160, scale=1 + .12 * math.sin(T * 13))
            put(L, emoji("automobile", 170).transpose(Image.FLIP_LEFT_RIGHT), 180 + ((T * 420) % 700), by0 + 210)
            w = (bx1 - bx0 - 60) * ((T * .15) % 1); box(L, bx0 + 30, by1 - 34, bx1 - 30, by1 - 20, (255, 255, 255, 90), 7); box(L, bx0 + 30, by1 - 34, bx0 + 30 + max(14, w), by1 - 20, RED + (255,), 7)
        else:
            put(L, emoji("framed-picture", 190), 540, by0 + 150)
        for i in range(4):
            tx = ix0 + 24 + i * 238; box(L, tx, by1 + 30, tx + 214, iy1 - 24, CARD2 + (255,), 16)
        if play:
            put(L, emoji("speaker-high-volume", 140), x1 - 60, y0 - 70, scale=1 + .1 * math.sin(T * 12))
            put(L, emoji("face-with-rolling-eyes", 130), 120, y1 + 170, scale=1 + .06 * math.sin(T * 6))
        else:
            put(L, emoji("muted-speaker", 130), x1 - 60, y0 - 70)
            if u > .6: put(L, badge("check"), 540, y1 + 190, scale=ease_out_back(clamp((u - .6) / .4)) or .01)
        return
    label(L, ph.get("title", "Settings"), ix0 + 40, iy0 + 60, 50, WHITE, f=F_BLACK)
    rows = ph.get("rows", []); rh = 112
    if s == "menu":
        tap = ph["tap"]; f = clamp(u / .9) * tap; fi = int(round(f)) if u < .9 else tap
        for i, r in enumerate(rows):
            yy = iy0 + 160 + i * rh; hot = i == fi
            box(L, ix0 + 30, yy - rh / 2 + 8, ix1 - 30, yy + rh / 2 - 8, ((YELLOW if hot and u > .9 else (CARD2 if hot else CARD)) + (255,)), 18,
                (WHITE + (255,)) if hot else None, 5)
            if r: label(L, r, ix0 + 70, yy, 50, INK if hot and u > .9 else WHITE, f=F_BLACK)
            else: bar(L, ix0 + 70, yy, 200 + (i * 97) % 220)
        ring(L, ix1 - 120, iy0 + 160 + tap * rh, u, .9)
        return
    if s == "toggles":
        for i, r in enumerate(rows):
            yy = iy0 + 180 + i * 150; off = u > .6 + i * .9
            box(L, ix0 + 30, yy - 60, ix1 - 30, yy + 60, (CARD2 if i == int(clamp((u - .2) / .9) * len(rows)) else CARD) + (255,), 18)
            label(L, r, ix0 + 70, yy, 48, WHITE, f=F_BLACK)
            box(L, ix1 - 230, yy - 38, ix1 - 60, yy + 38, ((GREEN if not off else (90, 94, 120)) + (255,)), 38)
            label(L, "On" if not off else "Off", ix1 - 145, yy, 40, INK if not off else WHITE, "mm", F_BLACK)
            ring(L, ix1 - 145, yy, u, .6 + i * .9)


# ---------- calendar (web calendar day view: back-to-back meetings -> 5-minute buffer) ----------
def calendar(L, ph, u, T, sc, prev):
    """sc: events=[name,..] (sample, 30-min each from 9:00), cal="Alex Rivera" (sample calendar name)
    states: packed | path(rows) (settings sidebar, highlights each row in turn) | buffer(options, pick) | gaps"""
    s = ph["state"]; x0, y0, x1, y1 = 40, 540, 1040, 1420
    box(L, x0, y0, x1, y1, (246, 248, 252, 255), 30, (150, 156, 190, 255), 5)
    box(L, x0, y0, x1, y0 + 60, (205, 212, 228, 255), 30)
    for i, c in enumerate((RED, YELLOW, GREEN)): box(L, x0 + 30 + i * 44, y0 + 18, x0 + 56 + i * 44, y0 + 44, c + (255,), 13)
    if s in ("packed", "gaps"):
        ev = sc.get("events", ["Team sync", "1:1 with Sam", "Budget review", "Client call"])
        top = y0 + 120; sh = 160; gx = x0 + 200
        dr = ImageDraw.Draw(L)
        for i in range(len(ev) + 1):
            yy = top + i * sh; hh = 9 + i // 2; mm = "00" if i % 2 == 0 else "30"
            label(L, "%d:%s" % (hh if hh <= 12 else hh - 12, mm), x0 + 40, yy, 36, (120, 126, 150), f=F_SEMI)
            dr.line([(gx, yy), (x1 - 30, yy)], fill=(215, 220, 232, 255), width=2)
        g = ease_in_out(clamp((u - .2) / .6)) if s == "gaps" else 0
        for i, n in enumerate(ev):
            ya = top + i * sh + 4; yb = top + (i + 1) * sh - 4 - (sh * 5 / 30) * g
            box(L, gx + 10, ya, x1 - 40, yb, (70, 140, 255, 255) if s == "gaps" else (255, 110, 120, 255), 14, None if s == "gaps" else (200, 40, 60, 255), 4)
            label(L, n, gx + 40, ya + 44, 42, WHITE, f=F_BLACK)
            end = ["9:30", "10:00", "10:30", "11:00", "11:30"][i] if s == "packed" else ["9:25", "9:55", "10:25", "10:55", "11:25"][i]
            st = ["9:00", "9:30", "10:00", "10:30", "11:00"][i]
            label(L, st + " – " + end, gx + 40, ya + 96, 32, (235, 240, 255), f=F_SEMI)
            if s == "gaps" and g > .8:
                gy = (yb + top + (i + 1) * sh) / 2
                box(L, x1 - 250, gy - 18, x1 - 50, gy + 18, GREEN + (255,), 18); label(L, "5 min", x1 - 150, gy, 28, INK, "mm", F_BLACK)
        if s == "packed":
            k = int(T * 2.5) % len(ev)
            put(L, emoji("person-running", 130), x1 - 120, top + k * sh + sh / 2 + 10 * math.sin(T * 12))
        if s == "gaps" and u > 1.0: put(L, badge("check"), 540, y1 + 110, scale=ease_out_back(clamp((u - 1.0) / .4)) or .01)
        return
    label(L, ph.get("title", "Settings"), x0 + 50, y0 + 120, 50, INK, f=F_BLACK)
    if s == "path":
        rows = ph["rows"]; step = 1.6 / max(1, len(rows))
        for i, r in enumerate(rows):
            yy = y0 + 250 + i * 140; hot = u > .3 + i * step
            box(L, x0 + 40 + i * 40, yy - 55, x1 - 40, yy + 55, ((220, 232, 255) if hot else (236, 239, 246)) + (255,), 20, (BLUE + (255,)) if hot else None, 4)
            im = text(r, F_BOLD, 42, 820 - i * 40, INK, INK, align="left"); put(L, im, x0 + 80 + i * 40 + im.width / 2, yy)
            ring(L, x1 - 120, yy, u, .3 + i * step)
        return
    if s == "buffer":
        label(L, ph.get("heading", "Event duration & buffer"), x0 + 50, y0 + 200, 40, (90, 96, 130), f=F_BOLD)
        opts = ph.get("options", ["None", "Start 5 minutes later", "End 5 minutes earlier"]); pick = ph.get("pick", 2)
        for i, o in enumerate(opts):
            yy = y0 + 320 + i * 140; on = (i == pick and u > .8) or (i == 0 and u <= .8)
            box(L, x0 + 40, yy - 56, x1 - 40, yy + 56, ((220, 232, 255) if i == pick and u > .8 else (236, 239, 246)) + (255,), 20)
            box(L, x0 + 80, yy - 24, x0 + 128, yy + 24, (255, 255, 255, 255), 24, (BLUE if on else (120, 126, 150)) + (255,), 5)
            if on: box(L, x0 + 92, yy - 12, x0 + 116, yy + 12, BLUE + (255,), 12)
            label(L, o, x0 + 160, yy, 44, INK, f=F_BLACK if i == pick else F_SEMI)
        ring(L, x0 + 104, y0 + 320 + pick * 140, u, .8)


# ---------- storage (phone storage almost full -> unused apps offloaded, data kept) ----------
def storage(L, ph, u, T, sc, prev):
    """states: full (storage bar nearly full, warning) | freed (unused apps fade out, bar shrinks, 'data kept' chip)"""
    s = ph["state"]; cx, cy, w, h = 540, 1000, 640, 880
    _phone(L, cx, cy, w, h, RED if s == "full" else None)
    xl, xr, top = cx - w / 2 + 40, cx + w / 2 - 40, cy - h / 2 + 100
    label(L, sc.get("title", "Storage"), xl, top + 30, 48, WHITE, f=F_BLACK)
    g = ease_in_out(clamp((u - .3) / .8)) if s == "freed" else 0
    box(L, xl, top + 100, xr, top + 160, (60, 64, 90, 255), 30)
    segs = [(RED, .5 * (1 - .6 * g)), (YELLOW, .28), (BLUE, .18)]; acc = xl
    for c, f in segs:
        ww = (xr - xl) * f; box(L, acc, top + 100, acc + ww, top + 160, c + (255,), 20); acc += ww
    if s == "full":
        label(L, "Almost Full", xl, top + 220, 42, RED + (int(190 + 60 * math.sin(T * 8)),), f=F_BLACK)
        put(L, emoji("warning", 100), xr - 50, top + 30, scale=1 + .1 * math.sin(T * 9))
    ics = ["video-game", "camera", "musical-note", "shopping-bags", "airplane", "books"]
    unused = {0, 3, 4}
    for i, n in enumerate(ics):
        ix = xl + 90 + (i % 3) * ((xr - xl - 180) / 2); iy = top + 360 + (i // 3) * 190
        a = 1 - .7 * g if i in unused else 1
        put(L, emoji(n, 120), ix, iy, alpha=a)
        if i in unused and s == "full": put(L, emoji("zzz", 60), ix + 55, iy - 55, alpha=.5 + .5 * math.sin(T * 4 + i))
    if s == "freed" and u > 1.0:
        e = ease_out_back(clamp((u - 1.0) / .4))
        im = text("Your data stays", F_BLACK, 44, 560, INK, INK); bw = im.width + 60
        box(L, cx - bw / 2, top + 720 - 45, cx + bw / 2, top + 720 + 45, GREEN + (255,), 45); put(L, im, cx, top + 720, scale=max(.01, e))
        put(L, badge("check"), xr + 80, top + 120, scale=ease_out_back(clamp((u - 1.2) / .4)) or .01)

KINDS.update({"streamer": streamer, "calendar": calendar, "storage": storage})


# ---------- carride (phone in a moving car: queasy -> Vehicle Motion Cues dots) ----------
def carride(L, ph, u, T, sc, prev):
    """states: queasy (car bumps, phone text sways, nauseated face) | cues (dots at screen edges drift with the car, calm)"""
    s = ph["state"]; cx, cy, w, h = 540, 1000, 600, 860
    sway = math.sin(T * 3.1) * (26 if s == "queasy" else 10); bump = abs(math.sin(T * 5.3)) * (14 if s == "queasy" else 4)
    # road + car window frame behind the phone
    box(L, 60, 560, 1020, 1440, (40, 60, 95, 255), 40)
    for i in range(6):
        v = (T * .9 + i / 6) % 1; x = 1020 - 960 * v
        box(L, x - 40, 1350, x + 40, 1370, (230, 210, 120, int(200 * math.sin(math.pi * v))), 8)
    put(L, emoji("oncoming-automobile", 120), 160, 650 + bump * .5)
    ccx = cx + sway; ccy = cy + bump
    _phone(L, ccx, ccy, w, h, None)
    xl = ccx - w / 2 + 60
    for i in range(8):   # lines of an article
        ww = [420, 380, 440, 300, 410, 360, 430, 250][i]
        wob = math.sin(T * 4 + i * .7) * (14 if s == "queasy" else 0)
        box(L, xl + wob, ccy - 300 + i * 70, xl + wob + ww, ccy - 276 + i * 70, (200, 206, 225, 255), 12)
    if s == "queasy":
        put(L, emoji("nauseated-face", 170), 880, 1240, scale=1 + .06 * math.sin(T * 7))
    else:
        # cue dots along both edges, drifting opposite the sway
        e = clamp(u / .4)
        for side in (-1, 1):
            for j in range(5):
                dy = (j - 2) * 150 - sway * 3; ex = ccx + side * (w / 2 - 34)
                r = 17
                box(L, ex - r, ccy + dy - r, ex + r, ccy + dy + r, (235, 240, 255, int(230 * e)), r, (20, 22, 34, int(255 * e)), 4)
        if u > .8: put(L, emoji("smiling-face-with-sunglasses", 160), 880, 1240, scale=ease_out_back(clamp((u - .8) / .4)) or .01)

KINDS.update({"carride": carride})


# ---------- emojipanel (Windows PC: Win + period opens the emoji panel) ----------
def emojipanel(L, ph, u, T, sc, prev):
    """sc: message (typed text), query (search word), pick (emoji name), grid=[emoji names]; states: typing | press | panel | inserted"""
    s = ph["state"]; x0, y0, x1, y1 = 60, 540, 1020, 1120
    box(L, x0, y0, x1, y1, (4, 5, 10, 255), 26, (160, 166, 195, 255), 10)
    box(L, 470, y1, 610, y1 + 44, (160, 166, 195, 255), 6); box(L, 380, y1 + 40, 700, y1 + 60, (160, 166, 195, 255), 10)
    box(L, x0 + 14, y0 + 14, x1 - 14, y1 - 14, (40, 90, 170, 255), 14)
    # message window
    wx0, wy0, wx1, wy1 = x0 + 50, y0 + 50, x1 - 50, y0 + 300
    box(L, wx0, wy0, wx1, wy1, (246, 248, 252, 255), 16); box(L, wx0, wy0, wx1, wy0 + 44, (200, 206, 220, 255), 16)
    for i in range(2): box(L, wx0 + 30, wy0 + 70 + i * 40, wx0 + 30 + [420, 300][i], wy0 + 88 + i * 40, (190, 196, 212, 255), 9)
    msg = sc.get("message", "Happy New Year, team!")
    shown = msg[: int(clamp(u / 1.2) * len(msg))] if s == "typing" else msg
    im = text(shown, F_BOLD, 40, 700, INK, INK, align="left"); tx = wx0 + 30
    put(L, im, tx + im.width / 2, wy0 + 200)
    caret_x = tx + im.width + 8
    pick = sc.get("pick", "party-popper")
    if s == "inserted" and u > .35:
        put(L, emoji(pick, 60), caret_x + 34, wy0 + 200, scale=ease_out_back(clamp((u - .35) / .35)) or .01); caret_x += 74
    if int(T * 3) % 2: box(L, caret_x, wy0 + 176, caret_x + 5, wy0 + 224, (20, 22, 34, 255), 2)
    if s == "typing":
        put(L, emoji("thinking-face", 120), 880, 1000, scale=1 + .06 * math.sin(T * 6))
    # emoji panel
    if s in ("panel", "inserted"):
        a = 1.0 if s == "panel" else 1 - clamp((u - .2) / .25)
        if a > 0:
            e = ease_out_back(clamp(u / .35)) if s == "panel" else 1
            pw, phh = 620, 280; px, py = 560, 975
            pn = Image.new("RGBA", (pw, phh), (0, 0, 0, 0)); d = ImageDraw.Draw(pn)
            d.rounded_rectangle([0, 0, pw - 1, phh - 1], 24, fill=(36, 40, 58, 255), outline=(150, 156, 190, 255), width=4)
            q = sc.get("query", "party")
            qs = q[: int(clamp((u - .5) / .8) * len(q))] if s == "panel" else q
            d.rounded_rectangle([30, 14, pw - 30, 70], 28, fill=(60, 64, 90, 255))
            d.text((70, 42), qs if qs else "", font=font(F_BOLD, 32), fill=WHITE, anchor="lm")
            put(L, pn, px, py, alpha=a, scale=max(.05, e))
            grid = sc.get("grid", ["party-popper", "confetti-ball", "balloon", "wrapped-gift", "partying-face", "clinking-glasses", "sparkles", "birthday-cake"])
            if e > .9:
                filt = s == "inserted" or u > 1.3
                items = grid[:4] if filt else grid
                for i, n in enumerate(items):
                    gx = px - pw / 2 + 95 + (i % 4) * 143; gy = py - phh / 2 + 130 + (i // 4) * 88
                    if n == pick and (filt and s == "panel" and u > 1.8):
                        box(L, gx - 48, gy - 48, gx + 48, gy + 48, YELLOW + (int(255 * a),), 20)
                    put(L, emoji(n, 76), gx, gy, alpha=a)
                    if n == pick and s == "panel" and filt: ring(L, gx, gy, u, 2.1)
    # keyboard: Win + .
    ks = sc.get("keys", ["Win", "."]); n = len(ks); kw = 260; gap = 120; tot = n * kw + (n - 1) * gap; kx0 = 540 - tot / 2; ky = 1300
    box(L, 40, ky - 140, 1040, ky + 140, (30, 34, 52, 255), 34, (90, 96, 130, 255), 4)
    for i, k in enumerate(ks):
        on = (s == "press" and u > .25 + i * .45) or (s == "panel" and u < .4)
        dn = 8 if on else 0; bx = kx0 + i * (kw + gap)
        box(L, bx, ky - 90 + dn, bx + kw, ky + 90 + dn, ((YELLOW if on else (205, 212, 228))) + (255,), 26)
        label(L, k, bx + kw / 2, ky + dn - (20 if k == "." else 0), 110 if k == "." else 64, INK, "mm", F_BLACK)
        if i < n - 1 and on: label(L, "+", bx + kw + gap / 2, ky, 80, YELLOW, "mm", F_BLACK)
    if s == "inserted" and u > .7: put(L, badge("check"), 930, 600, scale=ease_out_back(clamp((u - .7) / .4)) or .01)

KINDS.update({"emojipanel": emojipanel})


# ---------- snooze (Gmail-style web inbox: snooze an email, it comes back later) ----------
def snooze(L, ph, u, T, sc, prev):
    """sc: subject (sample), when (sample time label); states: pile | hover | pick | gone | back"""
    s = ph["state"]; x0, y0, x1, y1 = 40, 540, 1040, 1400
    box(L, x0, y0, x1, y1, (246, 248, 252, 255), 30, (150, 156, 190, 255), 5)
    box(L, x0, y0, x1, y0 + 60, (205, 212, 228, 255), 30)
    for i, c in enumerate((RED, YELLOW, GREEN)): box(L, x0 + 30 + i * 44, y0 + 18, x0 + 56 + i * 44, y0 + 44, c + (255,), 13)
    # left label column
    lx = x0 + 30
    for i, (nm, hot) in enumerate((("Inbox", s in ("pile", "hover", "pick", "back")), ("Snoozed", s == "gone"))):
        yy = y0 + 110 + i * 80
        if hot: box(L, lx, yy - 32, lx + 260, yy + 32, (210, 225, 255, 255), 32)
        label(L, nm, lx + 30, yy, 38, INK, f=F_BLACK if hot else F_SEMI)
    subj = sc.get("subject", "Q1 budget review")
    rx0, rx1 = x0 + 310, x1 - 20; ry0 = y0 + 90; rh = 100
    # which rows: target row index 1 in pile/hover/pick, removed in gone, back on top in back
    rows = list(range(7))
    gone_p = clamp((u - .1) / .5) if s == "gone" else (1 if s == "back" else 0)
    back_p = ease_out_back(clamp((u - 1.2) / .5)) if s == "back" else 0
    for i in rows:
        if i == 1: continue
        k = i if i < 1 else i - gone_p
        if s == "back": k = i + back_p * (1 if i < 1 else 0)
        yy = ry0 + k * rh
        if s == "back" and i > 1: yy = ry0 + (i - 1 + back_p) * rh
        if yy + rh > y1 - 10: continue
        box(L, rx0, yy, rx1, yy + rh - 10, (255, 255, 255, 255), 10)
        box(L, rx0 + 24, yy + 30, rx0 + 24 + 120 + (i * 37) % 60, yy + 56, (20, 22, 34, 255), 12)
        box(L, rx0 + 230, yy + 32, rx0 + 230 + 200 + (i * 53) % 160, yy + 54, (120, 126, 150, 255), 10)
    # the target email
    if s in ("pile", "hover", "pick"):
        yy = ry0 + rh; hot = s in ("hover", "pick")
        box(L, rx0, yy, rx1, yy + rh - 10, ((255, 246, 200) if hot else (255, 255, 255)) + (255,), 10, (230, 180, 40, 255) if hot else None, 4)
        label(L, subj, rx0 + 24, yy + 45, 36, INK, f=F_BLACK)
        if hot:
            for j in range(2): box(L, rx1 - 250 + j * 80, yy + 20, rx1 - 190 + j * 80, yy + 70, (205, 212, 228, 255), 12)
            cx = rx1 - 70
            box(L, cx - 36, yy + 9, cx + 36, yy + 81, ((YELLOW if s == "pick" or u > .9 else (228, 233, 245)) + (255,)), 14)
            put(L, emoji("alarm-clock", 52), cx, yy + 45)
            if s == "hover": cursor(L, rx0 + 300 + clamp(u / .8) * (cx - rx0 - 300) - 10, yy + 50); ring(L, cx, yy + 45, u, 1.0)
        if s == "pile":
            put(L, emoji("tired-face", 130), 900, y1 - 120, scale=1 + .05 * math.sin(T * 6))
    if s == "pick":
        e = ease_out_back(clamp(u / .35)); pw, phh = 520, 470
        pn = Image.new("RGBA", (pw, phh), (0, 0, 0, 0)); d = ImageDraw.Draw(pn)
        d.rounded_rectangle([0, 0, pw - 1, phh - 1], 22, fill=(255, 255, 255, 255), outline=(150, 156, 190, 255), width=4)
        for j in range(3): d.rounded_rectangle([40, 50 + j * 80, 40 + [300, 260, 330][j], 74 + j * 80], 12, fill=(190, 196, 212, 255))
        d.rounded_rectangle([20, 300, pw - 20, 400], 18, fill=(255, 235, 150, 255))
        d.text((pw / 2, 350), sc.get("when", "Mon, 9:00 AM"), font=font(F_BLACK, 44), fill=INK, anchor="mm")
        put(L, pn, 640, 1050, scale=max(.05, e))
        ring(L, 640, 1100, u, .9)
    if s == "gone":
        yy = ry0 + rh - gone_p * 40
        if gone_p < 1:
            box(L, rx0 + gone_p * 600, yy, rx1 + gone_p * 600, yy + rh - 10, (255, 246, 200, int(255 * (1 - gone_p))), 10)
        if u > .7:
            e = ease_out_back(clamp((u - .7) / .4))
            im = text(subj, F_BLACK, 24, 190, INK, INK); bw = 260
            box(L, lx, y0 + 250, lx + bw, y0 + 340, (255, 246, 200, 255), 16); put(L, im, lx + 150, y0 + 295, scale=max(.01, e))
            put(L, emoji("zzz", 44), lx + 30, y0 + 295, scale=max(.01, e))
    if s == "back":
        put(L, emoji("alarm-clock", 120), 900, y1 - 120, scale=1 + .12 * math.sin(T * 14) if u < 1.2 else 1)
        if u > 1.2:
            yy = ry0
            box(L, rx0, yy, rx1, yy + rh - 10, (255, 246, 200, int(255 * clamp((u - 1.2) / .3))), 10, (230, 180, 40, 255), 4)
            label(L, subj, rx0 + 24, yy + 45, 36, INK, f=F_BLACK)
        if u > 1.8: put(L, badge("check"), 900, y0 + 140, scale=ease_out_back(clamp((u - 1.8) / .4)) or .01)

KINDS.update({"snooze": snooze})
