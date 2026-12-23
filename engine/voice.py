"""Voiceover for v2 Shorts: Kokoro (open-weight TTS, Apache-2.0), runs locally on CPU.

The model files come from the kokoro-onnx GitHub release (GitHub is reachable from the cloud
workspace; Hugging Face is not). They are downloaded once into ~/.cache/afmp-voice.
Channel voice: af_heart (US English, warm female). Keep it the same on every Short so the
channel has one recognisable voice. Change only on owner request.
"""
import os, subprocess, hashlib, json
import numpy as np

CACHE = os.path.expanduser("~/.cache/afmp-voice")
REL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = ["kokoro-v1.0.int8.onnx", "voices-v1.0.bin"]
DEFAULT_VOICE = "af_heart"
SPEED = 1.12  # a touch faster than default: Shorts pace
SR = 24000
_K = None


def setup():
    """pip packages + model files (idempotent)."""
    try:
        import kokoro_onnx, soundfile  # noqa
    except ImportError:
        subprocess.run(["pip", "install", "--break-system-packages", "-q", "kokoro-onnx", "soundfile"], check=True)
    os.makedirs(CACHE, exist_ok=True)
    for f in FILES:
        p = os.path.join(CACHE, f)
        if not os.path.exists(p) or os.path.getsize(p) < 1_000_000:
            subprocess.run(["curl", "-sSL", "--retry", "3", "-o", p + ".part", REL + f], check=True)
            os.replace(p + ".part", p)


def _kokoro():
    global _K
    if _K is None:
        setup()
        from kokoro_onnx import Kokoro
        _K = Kokoro(os.path.join(CACHE, FILES[0]), os.path.join(CACHE, FILES[1]))
    return _K


def say(text, voice=DEFAULT_VOICE, speed=SPEED):
    """Return mono float32 samples at SR for one line (cached on disk by text+voice+speed)."""
    key = hashlib.sha1(json.dumps([text, voice, speed]).encode()).hexdigest()[:16]
    p = os.path.join(CACHE, "lines", key + ".npy")
    if os.path.exists(p):
        return np.load(p)
    s, sr = _kokoro().create(text, voice=voice, speed=speed, lang="en-us")
    assert sr == SR
    s = np.asarray(s, dtype=np.float32)
    # trim leading/trailing silence so timing is tight
    nz = np.where(np.abs(s) > 0.01)[0]
    if len(nz): s = s[max(0, nz[0] - int(0.03 * SR)): nz[-1] + int(0.08 * SR)]
    os.makedirs(os.path.dirname(p), exist_ok=True)
    np.save(p, s)
    return s
