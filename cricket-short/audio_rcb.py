"""Soundtrack for episode 4 (Ee Sala Cup Namdu). Usage: python3 audio_rcb.py out.wav
Everything is synthesized, so there are no copyrighted samples."""
import sys, wave
import numpy as np

SR, DUR = 44100, 37.4
N = int(SR * DUR)
rng = np.random.default_rng(4)
mix = np.zeros(N)
T = dict(hook=0, montage=2.0, rain=4.6, eighteen=6.4, final=9.0, win=14.4, lift=16.6, y2026=19.6, dhoni=25.6, end=34.0)
FINAL_WIN = 4.2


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


# ---- 0: cold-open hook: instant crowd roar + fanfare, then tape rewind ----
add(crowd(1.6), 0.0, .7)
add(fanfare(), 0.0, .8)
add(wail(1.5), 0.05, .35)
for fw in (0.0, .35, .8): add(pop(), fw, .4)
add(tape_rewind(.55), 1.48, .7)

# ---- 1: montage: upbeat bed + stamp per year ----
t0, i = T['montage'], 0
while t0 < T['rain'] - .1:
    add(kick(), t0, .55); add(hat(), t0 + .125, .2)
    if i % 2: add(snare(), t0, .3)
    i += 1; t0 += .25
for k in range(17):
    yr = 2008 + k
    add(stamp_thunk(), T['montage'] + k * .15 + .02, .55)
    if yr in (2009, 2011, 2016): add(blip(220, .14), T['montage'] + k * .15 + .03, .4)
add(sad_trombone(), T['rain'] - .2, .9)

# ---- 2: rain ----
add(rain(T['eighteen'] - T['rain']) * np.concatenate([np.linspace(0, 1, int(.3 * SR)), np.ones(int((T['eighteen'] - T['rain'] - .3) * SR))]), T['rain'], .35)
for k, fr in enumerate((392.0, 349.2, 311.1, 261.6)):
    add(flute(fr, .8), T['rain'] + .15 + k * .4, .2)

# ---- 3: 2025 ----
add(whoosh(), T['eighteen'] - .2, .5)
add(shimmer(), T['eighteen'] + .5, .7)
add(chime(), T['eighteen'] + .9, .5)
add(pop(), T['eighteen'] + 1.25, .5)

# ---- 4: final: heartbeat + ball ticks ----
add(whoosh(), T['final'] - .2, .5)
add(crowd(FINAL_WIN), T['final'], .18)
for k in range(7):
    add(heartbeat(), T['final'] + .9 + k * (.46 - k * .02), .5 + k * .05)
for k in range(6): add(tick(), T['final'] + 1.1 + k * .4, .5)
WIN = T['final'] + FINAL_WIN
add(crack_wood(), WIN - .05, .8)
add(crowd(9.0), WIN, .6)
add(fanfare(), WIN + .05, .8)
rage(WIN, T['win'] + .2, 160, .6)

# ---- 5: tears + trophy ----
add(wail(2.6), T['win'] + .3, .35)
for fw in (.3, .7, 1.2, 1.8, 2.3): add(pop(), T['win'] + fw, .4)
add(fanfare(), T['lift'] + .05, .9)
add(chime(), T['lift'] + .3, .5)
rage(T['lift'] + .3, T['y2026'], 150, .75)

# ---- 5b: 2026 back-to-back ----
Y = T['y2026']
add(whoosh(), Y - .2, .5)
add(stamp_thunk(), Y + .4, .6)
add(shimmer(), Y + .6, .5)
add(whoosh(), Y + .9, .4)
for k in range(4): add(hat(), Y + 1.2 + k * .25, .35)
add(crack_wood(), Y + 2.1, 1.0)
add(crowd(3.8), Y + 2.1, .55)
add(fanfare(), Y + 2.2, .8)
rage(Y + 3.6, T['dhoni'], 155, .75)
add(chime(), Y + 4.3, .4)

# ---- 6: Dhoni ----
add(whoosh(), T['dhoni'] - .2, .5)
D = T['dhoni']
calm_music(D + .1, D + 6.4)
add(slurp(), D + 1.0, .4)
add(pop(), D + 1.2, .5)
add(whoosh(), D + 2.8, .4)          # Rohit strolls in
add(pop(), D + 4.0, .5)             # "Same, bro."
add(np.concatenate([blip(330, .14), blip(500, .22)]), D + 5.7, .5)   # "...wait, what was I saying?" huh?
rage(D + 6.4, T['end'], 135, .9)
add(pop(), D + 6.9, .5)

# ---- 7: end ----
add(whoosh(), T['end'] - .2, .5)
rage(T['end'], DUR - .3, 140, .55)
add(pop(), T['end'] + .8, .5)
add(np.concatenate([blip(330, .14), blip(500, .22)]), T['end'] + 1.8, .45)

fade = int(.5 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)
mix = np.tanh(mix * 1.1)
mix = mix / np.max(np.abs(mix)) * 0.8
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("wrote", sys.argv[1])
