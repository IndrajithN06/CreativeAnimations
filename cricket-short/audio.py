"""Synthesize the soundtrack (music + SFX) for the Golden Bat short.
Usage: python3 audio.py out.wav
All sounds are generated from scratch (no samples), so they are royalty-free.
"""
import sys, wave
import numpy as np

SR = 44100
DUR = 23.0
N = int(SR * DUR)
rng = np.random.default_rng(1)
mix = np.zeros(N)


def add(sig, at, gain=1.0):
    i = int(at * SR)
    j = min(N, i + len(sig))
    if i < N:
        mix[i:j] += sig[: j - i] * gain


def tvec(d):
    return np.arange(int(d * SR)) / SR


def smooth(x, k):
    k = max(1, int(k))
    return np.convolve(x, np.ones(k) / k, mode="same")


def note(freq, d, kind="pluck"):
    t = tvec(d)
    if kind == "pluck":
        s = np.sign(np.sin(2 * np.pi * freq * t)) * 0.3 + np.sin(2 * np.pi * freq * t)
        return s * np.exp(-t * 7)
    if kind == "bass":
        s = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t)
        return s * np.minimum(1, t * 80) * np.exp(-t * 3)
    return np.sin(2 * np.pi * freq * t) * np.exp(-t * 4)


def kick():
    t = tvec(0.35)
    f = 45 + 110 * np.exp(-t * 25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def hat():
    t = tvec(0.06)
    n = rng.standard_normal(len(t))
    n = n - smooth(n, 4)
    return n * np.exp(-t * 70)


def snare():
    t = tvec(0.2)
    n = rng.standard_normal(len(t))
    return (n * 0.7 + np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 22)


def whoosh(d=0.5):
    t = tvec(d)
    n = rng.standard_normal(len(t))
    n = smooth(n, 6) - smooth(n, 40)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return n * env * 2.5


def boing(f0=320, f1=620, d=0.18):
    t = tvec(d)
    f = f0 + (f1 - f0) * (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)


def chime():
    t = tvec(1.2)
    s = sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * k) for fr, k in [(1318.5, 4), (1760, 5), (2637, 6)])
    return s / 3


def crack():
    t = tvec(0.4)
    n = rng.standard_normal(len(t)) * np.exp(-t * 60)
    click = np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 90)
    thump = np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 8) + 50) / SR) * np.exp(-t * 12)
    return n * 1.2 + click + thump


def crowd(d):
    t = tvec(d)
    n = rng.standard_normal(len(t))
    band = smooth(n, 8) - smooth(n, 60)
    wobble = 1 + 0.25 * np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * 0.7 * t)
    env = np.minimum(1, t / 0.25) * np.clip((d - t) / 1.2, 0, 1)
    return band * wobble * env * 3


def pop():
    t = tvec(0.25)
    n = rng.standard_normal(len(t))
    return smooth(n, 3) * np.exp(-t * 25) * 0.8 + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 15) * 0.6


def bonk():
    t = tvec(0.9)
    f = 260 * np.exp(-t * 3) + 70 + 25 * np.sin(2 * np.pi * 14 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4)


# ---------------- music: 120 bpm, C - Am - F - G ----------------
BEAT = 0.5
prog = [(130.81, [261.6, 329.6, 392.0]), (110.0, [220.0, 261.6, 329.6]),
        (87.31, [174.6, 220.0, 261.6]), (98.0, [196.0, 246.9, 293.7])]
melody = [523.3, 659.3, 784.0, 659.3, 587.3, 523.3, 440.0, 523.3]


def music_gain(t):
    if 11.5 <= t < 13.2:  # tension: drums drop out
        return 0.0
    if 17.0 <= t < 20.0:
        return 0.6
    return 1.0


beat_i = 0
t0 = 0.0
while t0 < DUR - 0.1:
    g = music_gain(t0)
    bar = int(t0 // 2) % 4
    root, chord = prog[bar]
    if g > 0:
        add(kick(), t0, 0.9 * g)
        add(hat(), t0 + BEAT / 2, 0.25 * g)
        if beat_i % 2 == 1:
            add(snare(), t0, 0.35 * g)
        add(note(root, BEAT, "bass"), t0, 0.45 * g)
        add(note(chord[beat_i % 3] * 2, 0.25, "pluck"), t0 + 0.25, 0.10 * g)
        add(note(melody[beat_i % 8], 0.3, "pluck"), t0, 0.12 * g)
    else:  # ticking tension hats
        add(hat(), t0, 0.35)
        add(hat(), t0 + BEAT / 2, 0.2)
    beat_i += 1
    t0 += BEAT

# ---------------- SFX ----------------
for c in (7.3, 11.3, 16.75, 19.8):
    add(whoosh(0.55), c, 0.5)
# Golden Bat hops in scene 1 (landings where |sin(pi*2.2*t)| == 0)
k = 1
while k / 2.2 < 7.0:
    add(boing(), k / 2.2, 0.25)
    k += 1
add(pop(), 8.3, 0.6)
add(chime(), 8.3, 0.5)
add(chime(), 8.8, 0.3)
add(crack(), 13.2, 1.0)
add(crowd(3.8), 13.2, 0.55)
for fw in (14.1, 14.5, 14.9, 15.4, 15.8):
    add(pop(), fw, 0.5)
add(bonk(), 18.25, 0.8)
add(boing(500, 200, 0.4), 18.3, 0.4)
add(pop(), 21.4, 0.5)
add(chime(), 21.45, 0.45)

# fades + normalise
fade = int(0.6 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)
mix[: int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))
mix = np.tanh(mix * 1.2)
mix = mix / np.max(np.abs(mix)) * 0.79
data = (mix * 32767).astype(np.int16)

with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(data.tobytes())
print("wrote", sys.argv[1])
