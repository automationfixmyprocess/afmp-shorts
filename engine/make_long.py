"""Render one 16:9 long-form video from a JSON spec.

Usage: python3 engine/make_long.py specs/long/<slug>.json
Writes out/<slug>.mp4, out/<slug>_check.png (grid of scene stills, 1 per scene)
and out/<slug>_chapters.txt (YouTube chapter timestamps from scenes with a "chapter" key).
Render ONE video at a time (stills use per-slug temp names, but CPU is limited).
"""
import sys, os, json, subprocess
os.environ["AFMP_WIDE"] = "1"
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import render, still
from blocks_wide import BUILDERS, endcard
import music

spec = json.load(open(sys.argv[1])); slug = spec["slug"]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(root, "out"); os.makedirs(out, exist_ok=True)

scenes, chapters, t0 = [], [], 0.0
for sc in spec["scenes"]:
    sc = dict(sc); kind = sc.pop("type"); ch = sc.pop("chapter", None)
    if ch: chapters.append((t0, ch))
    s = BUILDERS[kind](**sc); scenes.append(s); t0 += s[0]
scenes.append(endcard())
if spec.get("end_chapter"): chapters.append((t0, spec["end_chapter"]))

silent = os.path.join(out, slug + "_silent.mp4")
total = render(scenes, silent, None)
bounds = list(np.cumsum([d for d, _ in scenes])[:-1])
wav = os.path.join(out, slug + ".wav")
style = spec.get("music_style", "lofi")
music.make(total, bounds, seed=sum(map(ord, slug)) % 1000, key=spec.get("music_key", 0), path=wav, style=style)
final = os.path.join(out, slug + ".mp4")
# music bed quieter than in Shorts: viewers watch longer
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                "-filter:a", "volume=0.6", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", final + ".part.mp4"], check=True)
os.replace(final + ".part.mp4", final); os.remove(silent); os.remove(wav)

starts = np.cumsum([0] + [d for d, _ in scenes])
ims = []
for i in range(len(scenes)):
    p = os.path.join(out, f"_{slug}_s{i}.png"); still(scenes, starts[i + 1] - 0.35, p, None)
    ims.append(Image.open(p).resize((480, 270))); os.remove(p)
cols = 5; rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * 490, rows * 280), "white")
for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 490, (i // cols) * 280))
sheet.save(os.path.join(out, slug + "_check.png"))
fmt = lambda s: f"{int(s // 60)}:{int(s % 60):02d}"
open(os.path.join(out, slug + "_chapters.txt"), "w").write("\n".join(f"{fmt(a)} {b}" for a, b in chapters) + "\n")
print(json.dumps({"video": final, "seconds": round(total, 1), "chapters": [f"{fmt(a)} {b}" for a, b in chapters]}))
