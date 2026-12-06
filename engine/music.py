"""Original synthesized background music + scene whooshes (generated here, royalty-free).

Styles (pick per Short, rotate so back-to-back Shorts don't sound the same):
  lofi       84 bpm  mellow keys, swung hats, vinyl crackle      – calm explainers
  upbeat    122 bpm  four-on-the-floor, offbeat stabs, claps     – "hack"/wow tips
  (synthwave and tech are retired: the owner said they sound off)
  bright    110 bpm  marimba-style melody, shaker, claps         – feel-good/productivity
Usage: make(duration, scene_boundaries, seed, key, path, style="upbeat")
"""
import numpy as np, wave
from scipy.signal import lfilter

SR = 44100
STYLES = ["lofi", "upbeat", "bright"]
RETIRED = ["synthwave", "tech"]   # owner said these sound off (2026-12-07) - do not use


def note(m):
    return 440 * 2 ** ((m - 69) / 12)

def env(n, a, r):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e

def lp(x, k):  # one-pole low-pass, k in (0,1]
    return lfilter([k], [1, -(1 - k)], x)

def hp(x, k):
    return x - lp(x, k)

def saw(f, tt, harm=8):
    return sum(np.sin(2 * np.pi * f * h * tt) / h for h in range(1, harm + 1)) * 0.6

def add(out, s, sig):
    if s >= len(out): return
    L = min(len(sig), len(out) - s); out[s:s + L] += sig[:L]


# ---------- drum voices ----------
def kick(rng, L=0.35, punch=1.0):
    tt = np.arange(int(L * SR)) / SR
    f = 45 + 90 * np.exp(-tt * 35)
    return 0.7 * punch * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)

def snare(rng, L=0.25, tone=0.3):
    tt = np.arange(int(L * SR)) / SR
    nz = hp(rng.standard_normal(len(tt)), 0.2) * np.exp(-tt * 20)
    return 0.35 * nz + tone * np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 30)

def clap(rng, L=0.2):
    tt = np.arange(int(L * SR)) / SR
    e = np.exp(-tt * 28) + 0.6 * np.exp(-np.maximum(tt - 0.012, 0) * 40) * (tt > 0.012)
    return 0.22 * hp(rng.standard_normal(len(tt)), 0.35) * e

def hat(rng, L=0.05, open_=False):
    L = 0.22 if open_ else L
    tt = np.arange(int(L * SR)) / SR
    return 0.06 * hp(rng.standard_normal(len(tt)), 0.6) * np.exp(-tt * (14 if open_ else 80))

def rim(rng):
    tt = np.arange(int(0.06 * SR)) / SR
    return 0.25 * np.sin(2 * np.pi * 1700 * tt) * np.exp(-tt * 90)


# ---------- style definitions ----------
PROGS = {
    "minor": [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]],   # Am7 Fmaj7 Cmaj7 G7
    "pop":   [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]],                   # C G Am F
    "dark":  [[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55]],                   # Dm Bb F C
    "major": [[48, 52, 55, 59], [57, 60, 64], [53, 57, 60, 64], [55, 59, 62]],           # Cmaj7 Am Fmaj7 G
}

def make(duration, boundaries, seed=0, key=0, path="music.wav", style="upbeat"):
    if style not in STYLES: style = "upbeat"   # retired/unknown styles fall back
    rng = np.random.default_rng(seed)
    n = int(duration * SR); out = np.zeros(n)
    cfg = {"lofi": (84, "minor"), "upbeat": (122, "pop"), "synthwave": (100, "minor"),
           "tech": (112, "dark"), "bright": (110, "major")}[style]
    bpm, prog_name = cfg
    beat = 60 / bpm; bar = beat * 4; step = beat / 4
    prog = [[m + key for m in c] for c in PROGS[prog_name]]
    nbars = int(duration / bar) + 1
    chord_at = lambda tsec: prog[int(tsec / bar) % 4]

    # --- harmony ---
    for b in range(nbars):
        s = int(b * bar * SR); L = int((bar + 0.3) * SR); tt = np.arange(L) / SR
        ch = prog[b % 4]
        if style == "lofi":
            sig = sum(np.sin(2*np.pi*note(m)*tt) * (1 + 0.3*np.sin(2*np.pi*2.0*note(m)*tt)) for m in ch)
            sig *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.25 * tt)   # wobble
            add(out, s, 0.10 * lp(sig, 0.15) * env(L, 0.3, 0.4))
        elif style == "synthwave":
            sig = sum(saw(note(m), tt) + saw(note(m) * 1.004, tt) for m in ch)
            add(out, s, 0.06 * lp(sig, 0.1) * env(L, 0.4, 0.4))
        elif style == "upbeat":
            for k in range(4):   # offbeat stabs on the "and" of each beat
                st = int((b * bar + k * beat + beat / 2) * SR)
                Ls = int(0.18 * SR); ts = np.arange(Ls) / SR
                sig = sum(saw(note(m + 12), ts, 6) for m in ch)
                add(out, st, 0.13 * lp(sig, 0.4) * np.exp(-ts * 14))
            pad = sum(np.sin(2*np.pi*note(m)*tt) for m in ch)
            add(out, s, 0.045 * pad * env(L, 0.2, 0.3))
        elif style == "tech":
            pad = sum(np.sin(2*np.pi*note(m)*tt) for m in ch[:2])
            add(out, s, 0.11 * pad * env(L, 0.5, 0.5))
        elif style == "bright":
            pad = sum(np.sin(2*np.pi*note(m)*tt) + 0.2*np.sin(4*np.pi*note(m)*tt) for m in ch)
            add(out, s, 0.06 * pad * env(L, 0.15, 0.3))

    # --- bass ---
    for i in range(int(duration / (beat / 2)) + 1):
        tsec = i * beat / 2; s = int(tsec * SR); root = chord_at(tsec)[0] - 24
        if style in ("lofi",) and i % 4 not in (0, 3): continue
        if style == "bright" and i % 2: continue
        if style == "upbeat": m = root + (12 if i % 2 else 0)
        else: m = root
        Lb = int((beat / 2 * (2 if style in ("lofi", "bright") else 0.9)) * SR); tb = np.arange(Lb) / SR
        wave_ = saw(note(m), tb, 4) if style in ("synthwave", "upbeat") else np.sin(2*np.pi*note(m)*tb) + 0.5*np.sin(4*np.pi*note(m)*tb)
        add(out, s, (0.06 if style == "tech" else 0.13) * lp(wave_, 0.12) * env(Lb, 0.005, 0.05))

    # --- melody / arp ---
    if style in ("synthwave", "tech", "bright", "upbeat"):
        dt = step if style == "tech" else beat / 2
        pattern = {"synthwave": [0, 1, 2, 1, 3, 2, 1, 2], "tech": [0, 2, 1, 2, 0, 3, 1, 2],
                   "bright": [0, 2, 1, 3, 2, 1, 0, 2], "upbeat": [0, 2, 1, 2]}[style]
        melody_rng = np.random.default_rng(seed + 7)
        for i in range(int(duration / dt)):
            if style == "upbeat" and (int(i * dt / bar) % 2 == 0): continue   # arp every other bar
            if style == "bright" and melody_rng.random() < 0.25: continue      # rests make it melodic
            tsec = i * dt; ch = chord_at(tsec)
            m = ch[pattern[i % len(pattern)] % len(ch)] + (24 if style == "tech" else 12)
            Lm = int(0.35 * SR); tm = np.arange(Lm) / SR
            if style == "bright":    # marimba-ish
                sig = np.sin(2*np.pi*note(m)*tm) + 0.25*np.sin(2*np.pi*note(m)*4*tm)*np.exp(-tm*30)
                add(out, int(tsec * SR), 0.16 * sig * np.exp(-tm * 11))
            elif style == "tech":
                add(out, int(tsec * SR), 0.17 * lp(saw(note(m), tm, 4), 0.5) * np.exp(-tm * 22))
            else:
                add(out, int(tsec * SR), 0.08 * lp(saw(note(m), tm, 5), 0.3) * np.exp(-tm * 12))

    # --- drums ---
    nsteps = int(duration / step) + 1
    for i in range(nsteps):
        tsec = i * step
        if style == "lofi":   # swing the off 16ths
            if i % 2: tsec += step * 0.25
        s = int(tsec * SR); pos = i % 16
        if style == "lofi":
            if pos in (0, 10): add(out, s, 0.55 * kick(rng))
            if pos in (4, 12): add(out, s, 0.6 * snare(rng, tone=0.15))
            if pos % 2 == 0: add(out, s, 0.6 * hat(rng))
        elif style == "upbeat":
            if pos % 4 == 0: add(out, s, 0.6 * kick(rng, punch=1.1))
            if pos in (4, 12): add(out, s, clap(rng))
            if pos % 4 == 2: add(out, s, 0.7 * hat(rng, open_=True))
            if pos % 2 == 1: add(out, s, 0.35 * hat(rng))
        elif style == "synthwave":
            if pos in (0, 8): add(out, s, 0.6 * kick(rng))
            if pos in (4, 12): add(out, s, 0.9 * snare(rng, L=0.4, tone=0.4))
            if pos % 2 == 0: add(out, s, 0.5 * hat(rng))
        elif style == "tech":
            if pos in (0, 6, 8): add(out, s, 0.4 * kick(rng))
            if pos in (4, 12, 14): add(out, s, rim(rng))
            add(out, s, 0.3 * hat(rng))
        elif style == "bright":
            if pos in (0, 7, 8): add(out, s, 0.5 * kick(rng))
            if pos in (4, 12): add(out, s, 0.9 * clap(rng))
            if pos % 2 == 0: add(out, s, 0.45 * hat(rng, L=0.07))

    if style == "lofi":   # vinyl crackle
        crackle = (rng.random(n) > 0.9993) * rng.standard_normal(n) * 0.15
        out += lp(crackle, 0.5) + 0.004 * lp(rng.standard_normal(n), 0.05)

    # --- whooshes into each scene change ---
    for bnd in boundaries:
        s = int((bnd - 0.35) * SR); L = int(0.5 * SR)
        if s < 0 or s + L > n: continue
        tt = np.linspace(0, 1, L)
        nz = rng.standard_normal(L)
        y = np.empty(L); acc = 0.0; k = 0.02 + 0.25 * tt
        for j in range(L):
            acc += k[j] * (nz[j] - acc); y[j] = acc
        out[s:s + L] += 0.35 * y * np.sin(np.pi * tt) ** 2

    out *= env(n, 0.03, 0.8)
    out = np.tanh(out * 1.3)
    out = out / (np.max(np.abs(out)) + 1e-9) * 0.62
    pcm = (np.stack([out, out], 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
