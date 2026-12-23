"""Animated neon opening scene that matches the neon thumbnails (make_thumb.py).
Everything is on screen from the first frame, because viewers decide in the first 1-2 seconds."""
import io, math
from PIL import Image
from playwright.sync_api import sync_playwright
import make_thumb
from engine import W, H, put, clamp, ease_out_cubic, ease_out_back


def _layers(spec):
    """Render the thumbnail page once per element, transparent, so each can move on its own."""
    show = {"bg": None, "ring": ".r", "icon": ".i", "title": ".t", "sub": ".s"}
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto("about:blank")
        import os, tempfile
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "n.html")
            open(f, "w", encoding="utf-8").write(make_thumb.page_html(spec))
            pg.goto("file://" + f)
            pg.evaluate(make_thumb.FIT_JS)
            for name, sel in show.items():
                pg.evaluate("""([sel, bg]) => { for (const e of document.querySelectorAll('.t,.r,.i,.s')) e.style.visibility = (sel && e.matches(sel)) ? 'visible' : 'hidden';
                  if (!bg) document.body.style.background = 'transparent'; }""", [sel, name == "bg"])
                out[name] = Image.open(io.BytesIO(pg.screenshot(omit_background=name != "bg"))).convert("RGBA")
        b.close()
    return out


def neon_hook(lines, icon, sub, color="cyan", dur=2.4, cold=False):
    """cold=True (v2): fully lit from frame 0 (no switch-on flicker), constant slow push-in so every
    frame moves, sub line hidden (the voice says it). Use with a spoken hook line."""
    L_ = _layers({"lines": lines, "icon": icon, "sub": sub, "color": color})
    box = {k: L_[k].getbbox() for k in ("ring", "icon", "title", "sub")}
    im = {k: L_[k].crop(b) for k, b in box.items()}
    c = {k: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for k, b in box.items()}
    flick = [1, 1, .35, 1, .5, 1, 1, .7]  # neon sign switching on, ~0.3 s

    def f(L, t, d, T):
        L.alpha_composite(L_["bg"])
        if cold:
            z = 1.0 + 0.03 * t  # slow push-in on ring/icon only
            a = 0.9 + 0.1 * math.sin(t * 7)
            u = (t * 1.2) % 1
            put(L, im["ring"], c["ring"][0], c["ring"][1], alpha=0.4 * (1 - u), scale=z * (1 + 0.35 * ease_out_cubic(u)))
            put(L, im["ring"], c["ring"][0], c["ring"][1], alpha=a, scale=z)
            ic = im["icon"].rotate(7 * math.sin(t * 6.5), Image.BICUBIC, expand=True)
            put(L, ic, c["icon"][0], c["icon"][1] + 14 * math.sin(t * 5), scale=z * (1 + 0.06 * math.sin(t * 9)))
            put(L, im["title"], c["title"][0], c["title"][1], scale=1.06 - 0.06 * ease_out_back(clamp(t / 0.3)))
            return
        a = flick[int(t * 26)] if t * 26 < len(flick) else 0.88 + 0.12 * math.sin(t * 7)
        u = (t * 0.9) % 1  # ripple leaving the ring
        put(L, im["ring"], *c["ring"], alpha=0.38 * (1 - u), scale=1 + 0.32 * ease_out_cubic(u))
        put(L, im["ring"], *c["ring"], alpha=a)
        punch = 1.22 - 0.22 * ease_out_back(clamp(t / 0.35))
        ic = im["icon"].rotate(9 * math.sin(t * 6.5) * math.exp(-t * 0.5), Image.BICUBIC, expand=True)
        put(L, ic, c["icon"][0], c["icon"][1] + 12 * math.sin(t * 4), scale=punch)
        put(L, im["title"], *c["title"], scale=1.04 - 0.04 * ease_out_cubic(clamp(t / 0.25)))
        put(L, im["sub"], *c["sub"], scale=1 + 0.05 * math.exp(-((t - 0.8) / 0.16) ** 2))
    return (dur, f)
