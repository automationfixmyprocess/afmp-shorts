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

V2 = spec.get("format") == "v2"
LIST_KINDS = {"steps": "items", "labeled_rows": "rows", "tap_demo": "screens", "demo": "phases"}
GAP = 0.12      # pause between lines inside a scene
LEAD = 0.10     # voice starts this long after a scene starts (0 for the first scene)
TAIL = 0.30     # scene holds this long after its last line

if V2:
    import voice
    vname = spec.get("voice", voice.DEFAULT_VOICE)
    scene_specs = [dict(sc) for sc in spec["scenes"]]
    scene_specs.append({"type": "outro", **spec.get("outro", {}), "vo": spec.get("outro", {}).get("vo", "Follow for a new tech tip every day.")})
    scenes, placements, t0 = [], [], 0.0   # placements: (abs_time, samples)
    for idx, sc in enumerate(scene_specs):
        kind = sc.pop("type"); vo = sc.pop("vo", None)
        if vo is None: raise SystemExit(f"v2 scene {idx} ({kind}) has no 'vo' line")
        lines = vo if isinstance(vo, list) else [vo]
        lead = 0.0 if idx == 0 else LEAD
        clips, starts, cur = [], [], lead
        for ln in lines:
            a = voice.say(ln, vname); clips.append(a); starts.append(cur); cur += len(a) / voice.SR + GAP
        dur = round(cur - GAP + TAIL, 2)
        if kind in LIST_KINDS:
            n = len(sc[LIST_KINDS[kind]])
            if len(lines) == n: item_starts = starts
            elif len(lines) == n + 1: item_starts = starts[1:]
            else: raise SystemExit(f"scene {idx} ({kind}): vo needs {n} or {n+1} lines, got {len(lines)}")
            sc["starts"] = [max(0.0, x - 0.05) for x in item_starts]
            if kind == "tap_demo" and idx == 0: sc["instant"] = True
            # each tapped screen needs ~1.6 s to show the tap: stretch the last one if needed
            dur = max(dur, sc["starts"][-1] + (1.8 if kind == "tap_demo" else 0.8))
        if kind == "neon_hook": sc["cold"] = True
        if kind in ("statement", "bad_example", "big_number", "phone_message", "chips", "neon_hook", "outro"): sc["dur"] = dur
        elif kind == "good_example": sc["dur"] = max(dur, 0.6 + len(sc["body"]) / 32 + 0.8)
        else: sc["dur"] = dur
        if "rows" in sc: sc["rows"] = [tuple(r) for r in sc["rows"]]
        built = BUILDERS[kind](**sc)
        scenes.append(built)
        for st, a in zip(starts, clips): placements.append((t0 + st, a))
        t0 += built[0]
    silent = os.path.join(out, slug + "_silent.mp4")
    total = render(scenes, silent, None, fade=0.12)
    bounds = list(np.cumsum([d for d, _ in scenes])[:-1])
    mwav = os.path.join(out, slug + "_m.wav")
    style = spec.get("music_style") or music.STYLES[sum(map(ord, slug)) % len(music.STYLES)]
    music.make(total, bounds, seed=sum(map(ord, slug)) % 1000, key=spec.get("music_key", 0), path=mwav, style=style)
    # voice track at music SR, then duck music under the voice
    import wave as _w
    with _w.open(mwav) as w:
        msr, nch = w.getframerate(), w.getnchannels()
        m = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    m = m.reshape(-1, nch).mean(axis=1)
    v = np.zeros_like(m)
    for st, a in placements:
        a2 = np.interp(np.arange(int(len(a) * msr / voice.SR)) / msr * voice.SR, np.arange(len(a)), a)
        i = int(st * msr); L = min(len(a2), len(v) - i)
        if L > 0: v[i:i + L] += a2[:L]
    env = np.convolve(np.abs(v), np.ones(int(0.15 * msr)) / int(0.15 * msr), mode="same")
    duck = np.clip(env / 0.02, 0, 1)
    duck = np.convolve(duck, np.ones(int(0.25 * msr)) / int(0.25 * msr), mode="same")
    gain = 0.55 - 0.40 * duck            # music ~-5 dB alone, ~-15 dB under the voice
    mix = m * gain + v * 1.0
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.89
    wav = os.path.join(out, slug + ".wav")
    with _w.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(msr); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    os.remove(mwav)
    final = os.path.join(out, slug + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", final + ".part.mp4"], check=True)
    os.replace(final + ".part.mp4", final)
    os.remove(silent); os.remove(wav)
    TAG = None
else:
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
if V2:  # frame 0 (what the feed shows first) + the end of every spoken line
    times = [0.0] + [st + len(a) / voice.SR - 0.05 for st, a in placements]
else:   # last moment of each scene (most on screen)
    times = [starts[i + 1] - 0.35 for i in range(len(scenes))]
ims = []
for i, tm in enumerate(times):
    p = os.path.join(out, f"_s{i}.png"); still(scenes, tm, p, TAG)
    ims.append(Image.open(p).resize((360, 640))); os.remove(p)
sheet = Image.new("RGB", (370 * len(ims), 640), "white")
for i, im in enumerate(ims): sheet.paste(im, (i * 370, 0))
sheet.save(os.path.join(out, slug + "_check.png"))
print(json.dumps({"video": final, "check": os.path.join(out, slug + "_check.png"), "seconds": round(total, 1), "music_style": style,
                  "mb": round(os.path.getsize(final) / 1e6, 2)}))
