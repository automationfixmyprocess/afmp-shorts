"""Render one Short from a JSON spec.

Usage: python3 engine/make_short.py specs/<slug>.json
Writes out/<slug>.mp4 (upload copy, H.264 + AAC) and out/<slug>_check.png (contact sheet to eyeball).
The like/subscribe/share end card is appended automatically.
"""
import sys, os, json, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

spec_path = sys.argv[1]
spec = json.load(open(spec_path))
slug = spec["slug"]
os.environ["AFMP_THEME"] = spec.get("theme", "midnight")  # must be set before importing the engine
from engine import render, still
from blocks import BUILDERS, endcard, TAG
import music
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(root, "out"); os.makedirs(out, exist_ok=True)

scenes = []
for sc in spec["scenes"]:
    sc = dict(sc); kind = sc.pop("type")
    if "rows" in sc: sc["rows"] = [tuple(r) for r in sc["rows"]]
    scenes.append(BUILDERS[kind](**sc))
scenes.append(endcard())

silent = os.path.join(out, slug + "_silent.mp4")
total = render(scenes, silent, TAG)
bounds = list(np.cumsum([d for d, _ in scenes])[:-1])
wav = os.path.join(out, slug + ".wav")
style = spec.get("music_style") or music.STYLES[sum(map(ord, slug)) % len(music.STYLES)]
music.make(total, bounds, seed=sum(map(ord, slug)) % 1000, key=spec.get("music_key", 0), path=wav, style=style)
final = os.path.join(out, slug + ".mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", final + ".part.mp4"], check=True)
os.replace(final + ".part.mp4", final)
os.remove(silent); os.remove(wav)

# contact sheet: last moment of each scene (most on screen)
starts = np.cumsum([0] + [d for d, _ in scenes])
ims = []
for i in range(len(scenes)):
    p = os.path.join(out, f"_s{i}.png"); still(scenes, starts[i + 1] - 0.35, p, TAG)
    ims.append(Image.open(p).resize((360, 640))); os.remove(p)
sheet = Image.new("RGB", (370 * len(ims), 640), "white")
for i, im in enumerate(ims): sheet.paste(im, (i * 370, 0))
sheet.save(os.path.join(out, slug + "_check.png"))
print(json.dumps({"video": final, "check": os.path.join(out, slug + "_check.png"), "seconds": round(total, 1), "music_style": style,
                  "mb": round(os.path.getsize(final) / 1e6, 2)}))
