"""Soundtrack for episode 3 (Dhoni Review System). Usage: python3 audio_dhoni.py out.wav
Everything is synthesized, so there are no copyrighted samples."""
import sys, wave
import numpy as np

SR, DUR = 44100, 34.5
N = int(SR * DUR)
rng = np.random.default_rng(3)
mix = np.zeros(N)
T = dict(hook=0, appeal=3.6, track=8.8, appeal2=12.8, stump=17.0, finish=22.4, end=31.0)


def add(sig, at, gain=1.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if 0 <= i < N: mix[i:j] += sig[: j - i] * gain


def tv(d): return np.arange(int(d * SR)) / SR
def smooth(x, k): return np.convolve(x, np.ones(max(1, int(k))) / max(1, int(k)), mode="same")
def noise(d): return rng.standard_normal(int(d * SR))
def sweep(f, d): return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, (int(d * SR),))) / SR)


def flute(freq, d):
    t = tv(d)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5 * t)
    s = np.sin(2 * np.pi * np.cumsum(freq * vib) / SR) + 0.2 * np.sin(4 * np.pi * np.cumsum(freq * vib) / SR)
    env = np.minimum(1, t / 0.08) * np.exp(-t * 1.5)
    return s * env


def chirp():
    t = tv(0.09)
    return np.sin(2 * np.pi * np.cumsum(3000 + 1800 * np.sin(np.pi * t / 0.09)) / SR) * np.sin(np.pi * t / 0.09)


def kick():
    t = tv(0.3); return sweep(45 + 120 * np.exp(-t * 25), 0.3) * np.exp(-t * 10)


def snare():
    t = tv(0.2); return (noise(0.2) * .8 + np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 20)


def hat():
    t = tv(0.05); n = noise(0.05); return (n - smooth(n, 4)) * np.exp(-t * 80)


def guitar(freq, d):
    """distorted power chord"""
    t = tv(d)
    s = sum(np.sin(2 * np.pi * fr * t + 0.3 * np.sin(2 * np.pi * 3 * t)) for fr in (freq, freq * 1.5, freq * 2))
    return np.tanh(s * 1.5) * np.exp(-t * 3.0) * 0.5


def roar(d, pitch=140):
    """Short, warm growl (no longer a long distorted buzz): ~0.8s burst that fades out."""
    d = min(d, 0.85)
    t = tv(d)
    f0 = pitch * 0.8 * (1 + 0.06 * np.sin(2 * np.pi * 5 * t) + 0.2 * np.exp(-t * 5))
    saw = 2 * ((np.cumsum(f0) / SR) % 1) - 1
    rough = smooth(noise(d), 8) * 0.25
    body = np.tanh((saw + rough) * 1.2)
    warm = smooth(body, 14) - smooth(body, 70)
    env = np.minimum(1, t / 0.04) * np.exp(-t * 2.2)
    return warm * env * 2.0


def crowd(d):
    t = tv(d); n = noise(d); b = smooth(n, 8) - smooth(n, 60)
    return b * np.minimum(1, t / .3) * np.clip((d - t) / .8, 0, 1) * 3


def crack_wood():
    t = tv(0.5)
    return noise(0.5) * np.exp(-t * 50) + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 30) * .6 + \
        sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * 18) for fr in (420, 610)) * .3


def glass():
    t = tv(1.2); n = noise(1.2); hp = n - smooth(n, 3)
    tinkle = sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * k) for fr, k in [(3200, 6), (4100, 8), (5300, 9), (2700, 5)])
    return hp * np.exp(-t * 12) * 1.2 + tinkle * .25


def pop():
    t = tv(0.2); return smooth(noise(0.2), 3) * np.exp(-t * 25) * .8 + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 15) * .5


def whoosh(d=0.4):
    t = tv(d); n = noise(d); b = smooth(n, 6) - smooth(n, 40)
    return b * np.sin(np.pi * t / d) ** 2 * 2.5


def chime():
    t = tv(1.2)
    return sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * k) for fr, k in [(1318.5, 4), (1760, 5), (2637, 6)]) / 3


def buzz(d):
    t = tv(d)
    f = 230 + 40 * np.sin(2 * np.pi * 3 * t)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return saw * (0.5 + 0.5 * np.sin(2 * np.pi * 2.3 * t) ** 2) * .5


def inhale(d):
    t = tv(d); n = noise(d); b = smooth(n, 10) - smooth(n, 50)
    return b * np.sin(np.pi * t / d) * 1.5


def slurp():
    t = tv(0.6); n = noise(0.6)
    return (smooth(n, 12) - smooth(n, 80)) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * t)) * np.sin(np.pi * t / .6) * 2


# ---- calm sections: flute melody (pentatonic) + birds ----
penta = [523.3, 587.3, 659.3, 784.0, 880.0, 784.0, 659.3, 587.3]


def calm_music(start, end):
    i, t0 = 0, start
    while t0 < end - 0.3:
        add(flute(penta[i % 8], 0.9), t0, 0.22)
        if i % 2 == 0: add(flute(penta[(i + 4) % 8] / 2, 1.4), t0, 0.12)
        i += 1; t0 += 0.6


# ---- rage sections: rock beat + guitar + roar ----
def rage(start, end, pitch, gain=1.0):
    t0, i = start, 0
    while t0 < end - 0.05:
        add(kick(), t0, .9 * gain)
        add(hat(), t0 + .125, .3 * gain)
        if i % 2: add(snare(), t0, .5 * gain)
        if i % 4 == 0: add(guitar(82.4 if (i // 4) % 2 == 0 else 98.0, 1.0), t0, .2 * gain)
        i += 1; t0 += 0.25
    add(roar(end - start - 0.1, pitch), start, 0.45 * gain)
    add(crowd(end - start), start, 0.5 * gain)



def fanfare():
    out = np.zeros(int(1.6 * SR))
    for k, (fr, st, d) in enumerate([(523.3, 0, .18), (659.3, .18, .18), (784.0, .36, .18), (1046.5, .54, 1.0)]):
        t = tv(d)
        saw = sum(np.sin(2 * np.pi * fr * h * t) / h for h in range(1, 7))
        sig = saw * np.minimum(1, t / .02) * np.exp(-t * (1.2 if d > .5 else 6))
        i = int(st * SR); out[i:i + len(sig)] += sig
    return out * .5




def thud():
    t = tv(0.3); return sweep(60 + 80 * np.exp(-t * 30), 0.3) * np.exp(-t * 14) + smooth(noise(0.3), 20) * np.exp(-t * 30) * 2


def blip(fr, d=0.12):
    t = tv(d); return np.sin(2 * np.pi * fr * t) * np.exp(-t * 18)


def tick():
    t = tv(0.04); return (noise(0.04) - smooth(noise(0.04), 3)) * np.exp(-t * 120) + np.sin(2 * np.pi * 2500 * t) * np.exp(-t * 150)


def rotor(d):
    t = tv(d); n = noise(d); b = smooth(n, 30)
    return b * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 13 * t))) * np.sin(np.pi * t / d) * 6


def timestop():
    t = tv(0.8); return sweep(900 * np.exp(-t * 4) + 60, 0.8) * np.exp(-t * 2) * .6


def heartbeat():
    return np.concatenate([thud() * .9, np.zeros(int(.12 * SR)), thud() * .6])


def nope():
    return np.concatenate([blip(520, .16), blip(390, .26)])


# ---- music beds ----
calm_music(0.05, T['appeal'])
calm_music(T['appeal'] + 3.0, T['track'])
calm_music(T['appeal2'] + 2.1, T['stump'])
calm_music(T['end'], DUR - .3)

# ---- hook ----
add(chime(), 0.5, .5)
add(whoosh(0.3), 1.45, .5)
add(pop(), 1.9, .6)
add(whoosh(), 2.3, .4)

# ---- appeal 1 ----
for c in (T['appeal'], T['track'], T['appeal2'], T['stump'], T['finish'], T['end']):
    add(whoosh(), c - .2, .4)
add(thud(), T['appeal'] + .6, 1.0)
rage(T['appeal'] + 1.0, T['appeal'] + 2.1, 150)
add(nope(), T['appeal'] + 2.2, .5)
add(pop(), T['appeal'] + 3.0, .5)
for k in range(3): add(tick(), T['appeal'] + 3.4 + k * .25, .6)
add(chime(), T['appeal'] + 4.1, .6)
add(whoosh(0.3), T['appeal'] + 4.0, .5)

# ---- ball tracking ----
tt = tv(1.7)
add(np.sin(2 * np.pi * np.cumsum(300 + 500 * tt / 1.7) / SR) * .25, T['track'] + .2, .5)
for i, c in enumerate((1.0, 1.4, 2.0)): add(blip(880 + i * 220), T['track'] + c, .6)
add(fanfare(), T['track'] + 2.5, .6)
add(crowd(1.6), T['track'] + 2.5, .4)
add(pop(), T['track'] + 3.0, .5)

# ---- appeal 2 ----
add(crack_wood(), T['appeal2'] + .5, .6)
rage(T['appeal2'] + 1.0, T['appeal2'] + 2.1, 135)
add(slurp(), T['appeal2'] + 2.2, .45)
add(pop(), T['appeal2'] + 2.4, .5)
add(nope(), T['appeal2'] + 2.6, .35)

# ---- stumping ----
for k in range(4): add(hat(), T['stump'] + k * .25, .4)
add(crack_wood(), T['stump'] + 1.0, .9)
add(timestop(), T['stump'] + 1.2, .7)
for k in range(8): add(tick(), T['stump'] + 1.4 + k * .1, .5)
add(chime(), T['stump'] + 2.2, .5)

# ---- the finish ----
for k in range(3): add(heartbeat(), T['finish'] + .05 + k * .4, .7)
add(crack_wood(), T['finish'] + 1.2, 1.0)
add(rotor(1.2), T['finish'] + 1.3, .6)
add(crowd(7.5), T['finish'] + 1.2, .6)
add(fanfare(), T['finish'] + 1.9, .8)
for fw in (2.0, 2.4, 2.9, 3.6, 4.2, 5.0, 6.0, 6.8): add(pop(), T['finish'] + fw, .4)
rage(T['finish'] + 3.2, T['finish'] + 5.4, 150, .7)
add(pop(), T['finish'] + 5.9, .5)
add(pop(), T['end'] + .8, .5)

fade = int(.5 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)
mix = np.tanh(mix * 1.1)
mix = mix / np.max(np.abs(mix)) * 0.8
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("wrote", sys.argv[1])
