"""Original synthesized lo-fi/electronic bed + scene whooshes. Royalty-free (generated here)."""
import numpy as np, wave

SR = 44100

def note(m):  # midi -> Hz
    return 440 * 2 ** ((m - 69) / 12)

def env(n, a, r):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e

def lowpass(x, k):
    # simple one-pole
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += k * (x[i] - acc); y[i] = acc
    return y

def make(duration, boundaries, seed=0, key=0, path="music.wav"):
    rng = np.random.default_rng(seed)
    bpm = 104; beat = 60 / bpm; bar = beat * 4
    n = int(duration * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
    prog = [[m + key for m in c] for c in prog]
    # pads
    for b in range(int(duration / bar) + 1):
        s = int(b * bar * SR); e = min(n, int((b + 1) * bar * SR) + int(0.3 * SR))
        if s >= n: break
        tt = np.arange(e - s) / SR
        chord = prog[b % 4]
        sig = sum(np.sin(2 * np.pi * note(m) * tt) + 0.3 * np.sin(2 * np.pi * note(m) * 2.003 * tt) for m in chord)
        sig += 0.8 * np.sin(2 * np.pi * note(chord[0] - 24) * tt)  # bass
        out[s:e] += 0.07 * sig * env(e - s, 0.25, 0.35)
    # arp pluck on 8ths
    for i in range(int(duration / (beat / 2))):
        s = int(i * beat / 2 * SR)
        if s >= n: break
        chord = prog[int(i * beat / 2 / bar) % 4]
        m = chord[[0, 1, 2, 1][i % 4]] + 12
        L = min(int(0.3 * SR), n - s); tt = np.arange(L) / SR
        out[s:s + L] += 0.05 * np.sin(2 * np.pi * note(m) * tt) * np.exp(-tt * 14)
    # drums
    for i in range(int(duration / beat) + 1):
        s = int(i * beat * SR)
        if s >= n: break
        L = min(int(0.35 * SR), n - s); tt = np.arange(L) / SR
        if i % 2 == 0:
            f = 45 + 80 * np.exp(-tt * 30)
            out[s:s + L] += 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
        else:  # soft clap/snare
            nz = rng.standard_normal(L) * np.exp(-tt * 22)
            out[s:s + L] += 0.08 * (nz - lowpass(nz, 0.15))
        # hat on offbeat
        h = int((i + 0.5) * beat * SR)
        if h < n:
            Lh = min(int(0.05 * SR), n - h); th = np.arange(Lh) / SR
            nz = rng.standard_normal(Lh)
            out[h:h + Lh] += 0.035 * (nz - lowpass(nz, 0.3)) * np.exp(-th * 80)
    # whooshes into each scene change
    for bnd in boundaries:
        s = int((bnd - 0.35) * SR); L = int(0.5 * SR)
        if s < 0 or s + L > n: continue
        tt = np.linspace(0, 1, L)
        nz = rng.standard_normal(L)
        k = 0.02 + 0.25 * tt
        y = np.empty(L); acc = 0
        for j in range(L):
            acc += k[j] * (nz[j] - acc); y[j] = acc
        out[s:s + L] += 0.35 * y * np.sin(np.pi * tt) ** 2
    # fades + normalize
    out *= env(n, 0.05, 0.8)
    out = np.tanh(out * 1.2)
    out = out / np.max(np.abs(out)) * 0.6
    st = np.stack([out, out], 1)
    pcm = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
