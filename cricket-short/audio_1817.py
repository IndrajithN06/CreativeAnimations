"""Score for episode 10 ("18 & 17"). One melody told three ways: rock 2016, solo piano 2021, orchestra 2025.
Usage: python3 audio_1817.py out.wav  (original, fully synthesized, stereo)"""
import sys, wave
import numpy as np

SR, DUR = 44100, 40.0
N = int(SR * DUR)
rng = np.random.default_rng(1817)
L = np.zeros(N); R = np.zeros(N)
T = dict(hook=0, y16=3.0, walk=3.9, bump=4.6, split=5.2, cel=10.5, run=13.0, y21=17.0, y25=25.0, end=35.0)


def tv(d): return np.arange(max(1, int(d * SR))) / SR
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def smooth(x, k):
    k = max(1, int(k)); c = np.cumsum(np.concatenate([np.zeros(k), x]))
    return (c[k:] - c[:-k]) / k
def lp(x, hz): return smooth(smooth(x, SR / hz / 2), SR / hz / 2)
def noise(d): return rng.standard_normal(len(tv(d)))


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if i >= N or j <= i or i < 0: return
    a = (pan + 1) * np.pi / 4
    L[i:j] += sig[: j - i] * gain * np.cos(a) * 1.414; R[i:j] += sig[: j - i] * gain * np.sin(a) * 1.414


def env(d, a=.005, r=.05):
    t = tv(d); return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)


# ----------------------------- drums -----------------------------
def kick(g=1.0):
    t = tv(.35); return np.sin(2 * np.pi * np.cumsum(45 + 120 * np.exp(-t * 28)) / SR) * np.exp(-t * 9) * g
def snare():
    t = tv(.22); n = noise(.22); return ((n - smooth(n, 6)) * .7 + np.sin(2 * np.pi * 190 * t) * .5) * np.exp(-t * 18)
def rim():
    t = tv(.08); return (np.sin(2 * np.pi * 1700 * t) * .6 + noise(.08) * .4) * np.exp(-t * 60)
def hat(open_=False):
    d = .25 if open_ else .05; t = tv(d); n = noise(d); return (n - smooth(n, 3)) * np.exp(-t * (12 if open_ else 80)) * .6
def brush():
    t = tv(.18); n = noise(.18); return (n - smooth(n, 4)) * np.sin(np.pi * t / .18) * .35
def ride():
    t = tv(.6); n = noise(.6); hp = n - smooth(n, 2)
    return (hp * .4 + sum(np.sin(2 * np.pi * f * t) for f in (3150, 4270, 5510)) * .05) * np.exp(-t * 6)
def taiko(g=1.0):
    t = tv(.9); return (np.sin(2 * np.pi * np.cumsum(55 + 70 * np.exp(-t * 14)) / SR) * np.exp(-t * 4.5) + lp(noise(.9), 600) * np.exp(-t * 12) * 2) * g
def noisedrum(kind):
    if kind == 'k': return kick(.8)
    d = .12 if kind == 's' else .03; t = tv(d); n = rng.choice([-1., 1.], len(t)); return n * np.exp(-t * (25 if kind == 's' else 120)) * (.35 if kind == 's' else .15)


# ----------------------------- instruments -----------------------------
def square(m, d, duty=.5, vol=.25):
    t = tv(d); ph = (mtof(m) * t) % 1; return np.where(ph < duty, 1., -1.) * env(d, .003, .03) * np.exp(-t * 2) * vol
def organ(midis, d):
    t = tv(d); s = sum(sum(a * np.sin(2 * np.pi * mtof(m) * h * t) for h, a in ((1, 1), (2, .6), (3, .3), (4, .2))) for m in midis)
    return s / len(midis) * env(d, .004, .04) * .3
def steelpan(m, d=.9):
    t = tv(d); f = mtof(m) * (1 + .004 * np.exp(-t * 30))
    s = np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 3) + .25 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 6)
    return s * np.exp(-t * 3.2) * env(d, .002, .1) * .35
def bass(m, d, grit=1.0):
    t = tv(d); s = np.sin(2 * np.pi * mtof(m) * t); s = np.tanh(s * (1 + grit)) / np.tanh(1 + grit)
    return s * env(d, .01, .06) * .5
def rhodes(m, d):
    t = tv(d); f = mtof(m); idx = 1.6 * np.exp(-t * 4)
    return np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t)) * np.exp(-t * 1.6) * env(d, .004, .15) * .3
def brass(midis, d, bright=1.0):
    t = tv(d); s = np.zeros(len(t))
    for m in midis:
        for det in (-.08, .08):
            s += 2 * ((mtof(m) * 2 ** (det / 12) * t) % 1) - 1
    dark, light = lp(s, 500), lp(s, 2400 * bright)
    e = np.minimum(1, t / .03); mixk = np.exp(-t * 5)
    return (dark * (1 - mixk) + light * mixk) * e * np.clip((d - t) / .15, 0, 1) / len(midis) * .55
def choir(midis, d):
    t = tv(d); s = np.zeros(len(t))
    for m in midis:
        f0 = mtof(m)
        for h in range(1, 14):
            fh = f0 * h; amp = np.exp(-((fh - 750) / 260) ** 2) + .7 * np.exp(-((fh - 1150) / 300) ** 2) + .25 * np.exp(-((fh - 2600) / 500) ** 2) + .15 / h
            s += amp * np.sin(2 * np.pi * fh * t * (1 + .004 * np.sin(2 * np.pi * 5.2 * t)))
    return s / len(midis) * env(d, .5, .6) * .18
def musicbox(m, d=1.4):
    t = tv(d); f = mtof(m) * 2
    return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t * 8)) * np.exp(-t * 3.5) * env(d, .002, .1) * .3
def pad(midis, d):
    t = tv(d); s = sum(np.sin(2 * np.pi * mtof(m) * 2 ** (dt / 12) * t) for m in midis for dt in (-.06, .06))
    return s / (2 * len(midis)) * env(d, .6, .8) * .35


# ----------------------------- sfx -----------------------------
def whoosh(d=.45):
    t = tv(d); n = noise(d); return (smooth(n, 6) - smooth(n, 40)) * np.sin(np.pi * t / d) ** 2 * 2.2
def boom(d=1.4):
    t = tv(d); return np.sin(2 * np.pi * np.cumsum(32 + 80 * np.exp(-t * 6)) / SR) * np.exp(-t * 3) + lp(noise(d), 300) * np.exp(-t * 4) * 3
def crack():
    t = tv(.5); return noise(.5) * np.exp(-t * 55) * 1.2 + np.sin(2 * np.pi * 950 * t) * np.exp(-t * 30) * .6 + np.sin(2 * np.pi * 420 * t) * np.exp(-t * 16) * .3
def crowd(d):
    t = tv(d); n = noise(d); b = smooth(n, 8) - smooth(n, 60)
    return b * (1 + .25 * np.sin(2 * np.pi * 3.1 * t)) * np.minimum(1, t / .3) * np.clip((d - t) / .8, 0, 1) * 3
def pop():
    t = tv(.2); return smooth(noise(.2), 3) * np.exp(-t * 25) * .8 + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 15) * .5
def blip(m, d=.08, duty=.25): return square(m, d, duty, .3)
def gliss(f0, f1, d, wav='sq'):
    t = tv(d); f = f0 * (f1 / f0) ** (t / d); ph = np.cumsum(f) / SR
    s = np.where(ph % 1 < .5, 1., -1.) if wav == 'sq' else np.sin(2 * np.pi * ph)
    return s * env(d, .005, .05) * .3
def bonk():
    t = tv(.9); return np.sin(2 * np.pi * np.cumsum(260 * np.exp(-t * 3) + 70 + 25 * np.sin(2 * np.pi * 14 * t)) / SR) * np.exp(-t * 4)
def thud():
    t = tv(.3); return np.sin(2 * np.pi * np.cumsum(60 + 80 * np.exp(-t * 30)) / SR) * np.exp(-t * 14) + lp(noise(.3), 300) * np.exp(-t * 30) * 2
def heartbeat():
    return np.concatenate([thud() * .9, np.zeros(int(.12 * SR)), thud() * .6])
def clack():
    t = tv(.06); return (np.sin(2 * np.pi * 1200 * t) + noise(.06) * .5) * np.exp(-t * 80) * .5
def shepard(d):
    t = tv(d); s = np.zeros(len(t))
    for k in range(7):
        oct_ = (k + t / d * 1.0) % 7; f = 40 * 2 ** oct_
        s += np.exp(-((oct_ - 3.5) / 1.6) ** 2) * np.sin(2 * np.pi * np.cumsum(f) / SR)
    return s / 4 * env(d, .3, .2)
def creak():
    t = tv(.6); f = 180 + 60 * np.sin(2 * np.pi * 3 * t); saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return smooth(saw, 20) * np.sin(np.pi * t / .6) * .6
def slurp_yawn():
    t = tv(1.0); return np.sin(2 * np.pi * np.cumsum(320 * (1 - .55 * t) + 15 * np.sin(2 * np.pi * 5 * t)) / SR) * np.sin(np.pi * t) * .3
def spin_whoosh(d):
    t = tv(d); n = noise(d); b = smooth(n, 5) - smooth(n, 30)
    return b * np.sin(np.pi * t / d) * 2.2, np.sin(2 * np.pi * 3.2 * t)   # signal, pan LFO
def stamp():
    t = tv(.18); return np.sin(2 * np.pi * np.cumsum(110 * np.exp(-t * 10) + 50) / SR) * np.exp(-t * 20) + smooth(noise(.18), 6) * np.exp(-t * 40) * .8
def slide_whistle(d=.4):
    t = tv(d); return np.sin(2 * np.pi * np.cumsum(1400 - 900 * t / d) / SR) * np.sin(np.pi * t / d) * .5
def badumtss():
    out = np.zeros(int(1.0 * SR)); a = snare(); b = kick(); c = ride()
    out[:len(a)] += a * .6; i = int(.18 * SR); out[i:i + len(b)] += b * .6; i = int(.36 * SR); out[i:i + len(c)] += c[: len(out) - i] * 1.2
    return out



# ----------------------------- extra instruments -----------------------------
def piano(m, d, vel=1.0):
    t = tv(d); f0 = mtof(m); s = np.zeros(len(t))
    for h, a in ((1, 1), (2, .4), (3, .16), (4, .07), (5, .03)):
        s += a * np.sin(2 * np.pi * f0 * h * (1 + .0004 * h * h) * t) * np.exp(-t * (.9 + h * .8))
    return (s + np.sin(2 * np.pi * f0 * .5 * t) * np.exp(-t * 18) * .2) * np.minimum(1, t / .01) * vel * .45
def guitar(m, d, vel=1.0):
    t = tv(d); f0 = mtof(m)
    s = sum(np.sin(2 * np.pi * f0 * r * t) for r in (1, 1.5, 2)) / 3
    return np.tanh(s * 3.5) * np.exp(-t * 2.2) * env(d, .004, .06) * .32 * vel
def strings(midis, d):
    t = tv(d); s = np.zeros(len(t))
    for i, m in enumerate(midis):
        vib = 1 + .003 * np.sin(2 * np.pi * (5 + i * .2) * t) * np.minimum(1, t / 1.2)
        s += 2 * ((np.cumsum(np.full(len(t), mtof(m)) * vib) / SR) % 1) - 1
    return lp(s / len(midis), 1800)[:len(t)] * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7 * .45
def rainfall(d):
    n = noise(d); return (n - smooth(n, 3)) * .35 + (smooth(n, 4) - smooth(n, 30)) * .5
def tape_rewind(d):
    t = tv(d); f = 900 + 700 * np.sin(2 * np.pi * 11 * t) * (1 - t / d) + 1200 * (t / d)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .5 + (noise(d) - smooth(noise(d), 3)) * .3) * env(d, .03, .03)
def crash():
    t = tv(1.6); n = noise(1.6); return (n - smooth(n, 2)) * np.exp(-t * 2.6) * .7
def ding():
    t = tv(2.0); return sum(a * np.sin(2 * np.pi * fr * t) * np.exp(-t * k) for fr, a, k in ((1568, 1, 2), (3136, .4, 3), (4704, .2, 5))) * .35
def firework_pop():
    t = tv(.8); return (noise(.8) * np.exp(-t * 18) * .8 + (noise(.8) - smooth(noise(.8), 2)) * np.exp(-t * 3) * .25 * (np.sin(2 * np.pi * 23 * t) > 0))

# ----------------------------- the melody (D major) -----------------------------
#           (beat, midi, beats)
MEL = [(0, 74, 1), (1, 76, 1), (2, 78, 1.5), (3.5, 81, .5), (4, 79, 1), (5, 78, 1), (6, 76, 2),
       (8, 71, 1), (9, 74, 1), (10, 76, 1.5), (11.5, 78, .5), (12, 76, 1), (13, 74, 1), (14, 73, 1), (15, 74, 1)]
CH = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]]       # D  Bm  G  A
CH_MIN = [[47, 54, 59, 62], [43, 50, 55, 59], [38, 45, 50, 54], [45, 52, 57, 61]]  # Bm G D A (sadder order)

def rock(start, end, bpm=124, vol=1.0, melody=True, riff_oct=0):
    b = 60 / bpm; t0, beat = start, 0
    while t0 < end - .05:
        bar, bb = beat // 4, beat % 4
        if bb in (0, 2): add(kick(), t0, .8 * vol)
        if bb in (1, 3): add(snare(), t0, .5 * vol, .1)
        add(hat(), t0, .2 * vol, .35); add(hat(), t0 + b / 2, .15 * vol, .35)
        ch = CH[bar % 4]
        add(bass(ch[0] - 12, b * .9, 1.2), t0, .7 * vol)
        add(guitar(ch[1] + 12, b * .45, .7), t0 + b / 2, .55 * vol, -.35)
        if melody:
            for bt, m, ln in MEL:
                if int(bt) == (beat % 16): add(guitar(m + riff_oct, ln * b + .2), t0 + (bt - int(bt)) * b, .7 * vol, .25)
        beat += 1; t0 += b

# ---- hook: slow-motion swell, cut by a tape rewind ----
add(strings([62, 66, 69, 74, 78], 2.6), 0, .9)
add(choir([62, 66, 69], 2.4), .1, .7)
for k, m in enumerate((74, 76, 78, 81)): add(piano(m, 2.0, .8), .2 + k * .55, 1, .2)
add(crowd(2.4), 0, .35)
for fw in (.2, .7, 1.3): add(firework_pop(), fw, .45, -.3 + fw * .4)
add(tape_rewind(.55), 2.45, .8)

# ---- 2016: rock, the melody on guitar; drums land the shots ----
add(blip(84, .06), T['y16'] + .05, .4); add(blip(84, .06), T['y16'] + .2, .4); add(blip(88, .1), T['y16'] + .35, .4)  # scoreboard flicker
rock(T['walk'], T['run'], 124, .95)
add(crash(), T['bump'] + .3, .7); add(boom(.8), T['bump'] + .3, .6)
cyc = (T['cel'] - T['split']) / 4
for k in range(4): add(crack(), T['split'] + k * cyc + cyc * .55, .9, -.4 if k % 2 == 0 else .4)
add(crowd(T['run'] - T['cel'] + .5), T['cel'], .55); add(crash(), T['cel'], .8)

# ---- comedy run: the riff races, cymbal when the hat lands ----
add(gliss(400, 900, .3, 'sine'), T['run'] + .45, .35)
rock(T['run'] + .9, T['y21'] - .3, 200, .8, True, 12)
for k in range(3): add(whoosh(.35), T['run'] + .9 + k * .5, .7, -.6 + k * .6)
add(crash(), T['run'] + 2.9, .9)
add(pop(), T['run'] + 3.1, .4)

# ---- 2021: the same melody, alone on piano, rain underneath ----
add(rainfall(T['y25'] - T['y21'] + .8), T['y21'], .5)
b = 60 / 66; t0 = T['y21'] + .4
for bt, m, ln in MEL:
    add(piano(m - 12 + (0 if m not in (78, 81) else -1), ln * b + 1.6, .9), t0 + bt * b, 1, .1)
for k, ch in enumerate(CH_MIN):
    add(piano(ch[0], 4 * b + 1, .6), t0 + k * 4 * b, 1, -.25)
add(pad([47, 54, 59], T['y25'] - T['y21']), T['y21'], .35)

# ---- 2025: the melody returns on full orchestra + choir; drums for the trophy lift ----
Y = T['y25']
add(ding() * .6, Y + .4, .6)
add(boom(1.2), Y + .8, .8); add(crash(), Y + .8, .8)
b = 60 / 96; t0 = Y + .9
for bt, m, ln in MEL:
    add(brass([m, m - 12], ln * b * .95, .9), t0 + bt * b, .55, .1)
    add(strings([m + 12], ln * b + .3), t0 + bt * b, .4, -.2)
for k, ch in enumerate(CH):
    add(strings(ch + [ch[1] + 12], 4 * b + .4), t0 + k * 4 * b, .8)
    add(choir(ch[1:], 4 * b), t0 + k * 4 * b, .6)
    add(taiko(.6), t0 + k * 4 * b, .6)
add(crowd(10.0), Y + .9, .45)
for fw in (1.0, 1.4, 2.0, 2.6, 3.2, 4.4, 5.4, 6.4): add(firework_pop(), Y + fw, .45, -.5 + (fw % 1))
rock(Y + 4.8, Y + 6.4, 124, .7, False)                 # drums kick in for the trophy lift
add(crash(), Y + 4.8, .7)
# the chant: crowd claps on the beat, a wrong-footed clap a beat behind
for k in range(4):
    add(snare() * .8, Y + 6.4 + k * .5, .7, -.3); add(crowd(.2) * 1.5, Y + 6.4 + k * .5, .5)
    add(rim(), Y + 6.62 + k * .5, .6, .4)
add(slide_whistle(.4), Y + 8.4, .5)                    # the facepalm
add(badumtss(), Y + 9.0, .8)

# ---- end: the 2016 riff one last time, the third glove, the bell ----
rock(T['end'], T['end'] + 2.9, 124, .8)
add(heartbeat(), T['end'] + 2.4, .6)
add(crash(), T['end'] + 3.0, 1.0); add(boom(1.0), T['end'] + 3.0, .9)
add(pop(), T['end'] + 3.2, .5); add(blip(76, .05), T['end'] + 3.6, .5)
add(ding(), T['end'] + 3.7, 1.0)
for k, m in enumerate((74, 78, 81, 86)): add(piano(m, 2.0, .7), T['end'] + 3.8 + k * .18, 1, -.3 + k * .2)

# =============================== MIX ===============================
def ir(seed, rt=1.8):
    r = np.random.default_rng(seed); t = tv(rt)
    x = r.standard_normal(len(t)) * np.exp(-t * 6.9 / rt); x = lp(x, 7000)[: len(t)]; x[: int(.01 * SR)] = 0
    return x / np.sqrt((x ** 2).sum())
def conv(x, h):
    n = len(x) + len(h); nf = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(h, nf), nf)[: len(x)]
wl, wr = conv(L, ir(1)), conv(R, ir(2))
st = np.stack([L * .82 + wl * .32 + wr * .05, R * .82 + wr * .32 + wl * .05], 1)
fo = int(.4 * SR); st[-fo:] *= np.linspace(1, 0, fo)[:, None]
st = np.tanh(st * 1.1); st = st / np.max(np.abs(st)) * .8
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print("wrote", sys.argv[1])
