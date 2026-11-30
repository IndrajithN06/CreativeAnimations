"""Soundtrack for episode 6 (Travis Headache). Usage: python3 audio_headache.py out.wav
Everything is synthesized, so there are no copyrighted samples."""
import sys, wave
import numpy as np

SR, DUR = 44100, 34.5
N = int(SR * DUR)
rng = np.random.default_rng(6)
mix = np.zeros(N)
T = dict(open=0, clinic=3.2, xray=6.4, sym1=9.8, sym2=12.0, dose=14.6, relapse=19.0, cure=22.0, twist=26.2, end=31.2)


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



def stamp_thunk():
    t = tv(0.18); return sweep(110 * np.exp(-t * 10) + 50, 0.18) * np.exp(-t * 20) + smooth(noise(0.18), 6) * np.exp(-t * 40) * .8


def sad_trombone():
    out = []
    for fr, d in ((311, .3), (293.7, .3), (277.2, .3), (261.6, .9)):
        t = tv(d)
        vib = 1 + (0.02 * np.sin(2 * np.pi * 6 * t) if d > .5 else 0)
        saw = sum(np.sin(2 * np.pi * np.cumsum(fr * h * vib * np.ones_like(t)) / SR) / h for h in range(1, 6))
        out.append(saw * np.minimum(1, t / .03) * np.clip((d - t) / .08, 0, 1))
    return np.concatenate(out) * .35


def rain(d):
    n = noise(d); return (n - smooth(n, 3)) * .5 + (smooth(n, 4) - smooth(n, 30)) * .6


def shimmer():
    t = tv(1.6)
    return sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * 2) * np.sin(np.pi * np.clip(t / 1.6, 0, 1)) for fr in (1046.5, 1318.5, 1568, 2093)) / 4


def wail(d):
    t = tv(d)
    f0 = 420 + 140 * np.sin(2 * np.pi * 1.7 * t) + 30 * np.sin(2 * np.pi * 7 * t)
    saw = 2 * ((np.cumsum(f0) / SR) % 1) - 1
    return (smooth(saw, 5) - smooth(saw, 30)) * np.sin(np.pi * t / d) * 1.2


def tape_rewind(d):
    t = tv(d)
    f0 = 900 + 700 * np.sin(2 * np.pi * 11 * t) * (1 - t / d) + 1200 * (t / d)
    s = np.sin(2 * np.pi * np.cumsum(f0) / SR)
    n = noise(d); hiss = n - smooth(n, 3)
    return (s * .5 + hiss * .3) * np.minimum(1, t / .05) * np.clip((d - t) / .05, 0, 1)



def note(freq, d, kind="pluck"):
    t = tv(d)
    if kind == "bass":
        s = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t)
        return s * np.minimum(1, t * 80) * np.exp(-t * 3)
    s = np.sign(np.sin(2 * np.pi * freq * t)) * 0.3 + np.sin(2 * np.pi * freq * t)
    return s * np.exp(-t * 7)


def boom(d=1.2):
    t = tv(d); return sweep(30 + 90 * np.exp(-t * 6), d) * np.exp(-t * 3) * 1.2 + smooth(noise(d), 40) * np.exp(-t * 5) * 3


def shing():
    t = tv(.6); return sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * k) for fr, k in ((2600, 6), (3900, 8), (5200, 10))) / 3 * np.minimum(1, t / .005)


def riser(d, f0=60, f1=420):
    t = tv(d); f = f0 * (f1 / f0) ** (t / d)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    n = smooth(noise(d), 6)
    return (smooth(saw, 10) * .5 + n * .4) * (t / d) ** 1.5


def beep(fr=1800, d=.06):
    t = tv(d); return np.sign(np.sin(2 * np.pi * fr * t)) * .3 * np.exp(-t * 20)


def beam(d):
    t = tv(d)
    a = 2 * ((np.cumsum(np.full(len(t), 110.0) * (1 + .01 * np.sin(2 * np.pi * 7 * t))) / SR) % 1) - 1
    b = 2 * ((np.cumsum(np.full(len(t), 112.5)) / SR) % 1) - 1
    s = smooth(a + b, 8) * (0.7 + 0.3 * np.sin(2 * np.pi * 13 * t))
    return s * np.minimum(1, t / .2) * .5 + smooth(noise(d), 3) * .15


def slide_whistle(d=.5, up=False):
    t = tv(d); f = (500 + 900 * (t / d)) if up else (1400 - 900 * (t / d))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * .6


def wind(d):
    n = noise(d); return (smooth(n, 30) - smooth(n, 200)) * 4 * np.sin(np.pi * np.arange(len(n)) / len(n))


def gavel():
    t = tv(.25); return np.sin(2 * np.pi * 900 * t) * np.exp(-t * 40) + smooth(noise(.25), 4) * np.exp(-t * 50)


def bed(start, end, gain=.5, bpm=124):   # driving anime-battle beat
    beat = 60 / bpm / 2; t0, i = start, 0
    while t0 < end - .05:
        if i % 2 == 0: add(kick(), t0, .7 * gain)
        add(hat(), t0, .18 * gain)
        if i % 4 == 2: add(snare(), t0, .45 * gain)
        if i % 8 == 0: add(note(73.4 if (i // 8) % 2 == 0 else 82.4, beat * 6, 'bass'), t0, .5 * gain)
        i += 1; t0 += beat



def drone(d, f0=55):
    t = tv(d); return (np.sin(2 * np.pi * f0 * t) + .5 * np.sin(2 * np.pi * f0 * 1.5 * t + np.sin(2 * np.pi * .3 * t))) * np.minimum(1, t / .3) * np.clip((d - t) / .3, 0, 1) * .5


def projector(d):
    t0, out = 0.0, np.zeros(int(d * SR))
    while t0 < d - .05:
        c = tick(); i = int(t0 * SR); out[i:i + len(c)] += c[: len(out) - i] * .6; t0 += 1 / 12
    return out


def creak():
    t = tv(.6); f = 180 + 60 * np.sin(2 * np.pi * 3 * t)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return smooth(saw, 20) * np.sin(np.pi * t / .6) * .6


# ---- 0: the nightmare ----
add(drone(3.2, 49), 0.0, .6)
add(boom(1.4), 0.0, .9)
add(crowd(0.8) * .0, 0, 0)
for k in range(4): add(heartbeat(), .3 + k * .7, .55)
add(boom(1.0), 1.25, .5)          # second thunder with the window flash
add(np.concatenate([blip(700, .08), blip(620, .08), blip(700, .08), blip(620, .1)]), .5, .35)   # "haha" stab

# ---- 1: clinic ----
add(whoosh(), T['clinic'] - .2, .45)
calm_music(T['clinic'] + .1, T['xray'])
add(pop(), T['clinic'] + .1, .45)
add(pop(), T['clinic'] + 1.7, .45)

# ---- 2: X-ray ----
add(beam(1.3) * .5, T['xray'], .5)
add(shimmer(), T['xray'] + .3, .6)
add(boom(1.0), T['xray'] + 1.3, 1.0)
add(stamp_thunk(), T['xray'] + 1.3, .9)

# ---- 3/4: symptoms (old film) ----
add(projector(T['dose'] - T['sym1']), T['sym1'], .5)
for k, fr in enumerate((392.0, 349.2, 311.1, 293.7, 261.6, 246.9)):
    add(flute(fr, .8), T['sym1'] + .1 + k * .75, .22)
add(crack_wood(), T['sym1'] + .7, .5)
add(wind(2.4), T['sym2'] + 1.2, .5)
add(sad_trombone(), T['dose'] - 1.6, .7)

# ---- 5: REVENGE (92 off 41) ----
add(pop(), T['dose'] + .1, .5)
add(chime(), T['dose'] + .2, .5)
add(riser(1.0, 60, 500), T['dose'] + .1, .55)
D = T['dose'] + 1.1
bed(D, T['relapse'], .6, 140)
add(crack_wood(), D + .55, 1.0); add(crowd(1.2), D + .6, .5)
add(crack_wood(), D + 1.75, 1.0); add(crowd(2.0), D + 1.8, .55)
add(fanfare(), D + 2.4, .55)

# ---- 6: relapse ----
add(whoosh(), T['relapse'] - .2, .45)
add(crack_wood(), T['relapse'] + .1, .6)
add(crowd(1.5), T['relapse'] + .15, .3)
add(stamp_thunk(), T['relapse'] + 1.0, .7)
add(sad_trombone(), T['relapse'] + 1.1, .6)
add(pop(), T['relapse'] + 1.5, .45)

# ---- 7: the cure ----
add(whoosh(), T['cure'] - .2, .45)
for k in range(2): add(hat(), T['cure'] + k * .25, .4)
add(crack_wood(), T['cure'] + .6, .9)
add(boom(.9), T['cure'] + .6, .6)
add(crowd(3.4), T['cure'] + .65, .55)
add(fanfare(), T['cure'] + 2.1, .9)
bed(T['cure'] + 2.1, T['twist'], .5, 128)
for fw in (2.2, 2.6, 3.1): add(pop(), T['cure'] + fw, .4)
add(pop(), T['cure'] + 3.0, .5)

# ---- 8: the twist ----
calm_music(T['twist'] + .1, T['twist'] + 4.0)
add(creak(), T['twist'] + .15, .6)
add(pop(), T['twist'] + 1.0, .45)
add(pop(), T['twist'] + 2.6, .45)
add(np.concatenate([blip(500, .14), blip(330, .22)]), T['twist'] + 2.7, .5)
add(slide_whistle(.35), T['twist'] + 3.95, .6)
for d in (.15, .2): add(thud(), T['twist'] + 4.0 + d, .9)

# ---- 9: end ----
add(whoosh(), T['end'] - .2, .45)
bed(T['end'], DUR - .3, .45, 124)
add(pop(), T['end'] + .3, .45)
add(pop(), T['end'] + .8, .45)

fade = int(.5 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)
mix = np.tanh(mix * 1.1)
mix = mix / np.max(np.abs(mix)) * 0.8
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("wrote", sys.argv[1])
