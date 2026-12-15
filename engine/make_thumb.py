"""Neon title thumbnail (9:16) for a Short. Owner picked this style on 2026-12-15.

Usage: python3 engine/make_thumb.py <slug> [<slug> ...]   -> thumbnails/<slug>.jpg (2160x3840)
Reads each slug's entry in thumbnails/thumbs.json:
  "<slug>": {"lines": ["VIDEO TO", "PHOTO"], "icon": "camera-with-flash", "sub": "new in iOS 27", "color": "cyan"}
lines: 2 short lines from the title (<= ~11 characters each; line 2 glows). icon: a name from the
Fluent Emoji set (MIT, github.com/microsoft/fluentui-emoji). color: cyan | pink | green | gold | violet.
Text sits in the middle 4:5 area because YouTube may crop the top and bottom.
"""
import html, json, os, re, subprocess, sys, tarfile, tempfile
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICON_PKG = "@iconify-json/fluent-emoji@1.2.7"
COLORS = {"cyan": ("#35f0ff", "#5b21d6"), "pink": ("#ff5fc4", "#a3163f"), "green": ("#4dff9a", "#0b6b5a"),
          "gold": ("#ffd84a", "#a8480a"), "violet": ("#b78cff", "#2433c4")}

# shrink the title / sub line until they fit inside the side margins
FIT_JS = """async () => { await document.fonts.ready;
              for (const [box, max] of [['.t', 980], ['.s', 940]]) { const e = document.querySelector(box);
                const w = Math.max(...[...e.querySelectorAll('span')].map(s => s.getBoundingClientRect().width));
                if (w > max) e.style.fontSize = parseFloat(getComputedStyle(e).fontSize) * max / w + 'px'; } }"""


def icon_svg(name):
    cache = os.path.join(tempfile.gettempdir(), "afmp-fluent-emoji")
    path = os.path.join(cache, "package", "icons.json")
    if not os.path.exists(path):
        os.makedirs(cache, exist_ok=True)
        tgz = subprocess.run(["npm", "pack", ICON_PKG, "--silent"], cwd=cache, check=True,
                             capture_output=True, text=True).stdout.strip().splitlines()[-1]
        with tarfile.open(os.path.join(cache, tgz)) as t:
            t.extractall(cache, filter="data")
    pack = json.load(open(path, encoding="utf-8"))
    if name not in pack["icons"]:
        close = [k for k in pack["icons"] if any(p in k for p in name.split("-"))][:20]
        raise SystemExit(f"Unknown icon '{name}'. Similar: {close}")
    i = pack["icons"][name]
    w, h = i.get("width", pack.get("width", 32)), i.get("height", pack.get("height", 32))
    return f'<svg viewBox="0 0 {w} {h}" width="100%" height="100%">{i["body"]}</svg>'


def page_html(t):
    glow, bg = COLORS[t.get("color", "cyan")]
    lines = "".join(f'<div class="l{i}"><span>{html.escape(s)}</span></div>' for i, s in enumerate(t["lines"]))
    font = "file://" + os.path.join(ROOT, "fonts", "InterDisplay-Black.otf")
    return f"""<meta charset="utf-8"><style>
@font-face{{font-family:I;src:url({font})}} *{{margin:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:I;color:#fff;text-align:center;
 background:radial-gradient(circle at 50% 58%,{bg}cc 0,#0b0920 52%)}}
.t{{position:absolute;left:0;right:0;top:310px;font-size:190px;line-height:1;letter-spacing:-.015em;white-space:nowrap}}
.l1{{color:{glow};text-shadow:0 0 50px {glow}aa}}
.r{{position:absolute;left:0;top:570px;width:1080px;height:1080px;background:radial-gradient(circle closest-side,
 {glow}00 43%,{glow}14 48%,{glow}40 54%,{glow}99 60%,{glow} 60.4%,{glow} 62.8%,{glow}99 63.2%,{glow}40 69%,{glow}14 76%,{glow}00 84%)}}
.i{{position:absolute;left:290px;top:860px;width:500px;height:500px;transform:rotate(-6deg);filter:drop-shadow(0 0 60px #000a)}}
.s{{position:absolute;left:0;right:0;top:1520px;font-size:80px;white-space:nowrap}}</style>
<div class="t">{lines}</div><div class="r"></div><div class="i">{icon_svg(t["icon"])}</div><div class="s"><span>{html.escape(t["sub"])}</span></div>"""


def main(slugs):
    specs = json.load(open(os.path.join(ROOT, "thumbnails", "thumbs.json"), encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=2)
        for slug in slugs:
            out = os.path.join(ROOT, "thumbnails", slug + ".jpg")
            f = os.path.join(tmp, "t.html")
            with open(f, "w", encoding="utf-8") as fh:
                fh.write(page_html(specs[slug]))
            pg.goto("file://" + f)
            pg.evaluate(FIT_JS)
            pg.screenshot(path=out, type="jpeg", quality=88)
            print(out, round(os.path.getsize(out) / 1e6, 2), "MB")
        b.close()


if __name__ == "__main__":
    main(sys.argv[1:])
