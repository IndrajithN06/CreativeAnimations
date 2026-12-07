"""Score for episode 15 ("43 Wickets. Still Dropped?"): one continuous cinematic piece in D minor, 120 bpm.
Emotion first (piano, cello), then aggression (taikos, low brass, string ostinato); one theme carried across every scene.
Usage: python3 audio_siraj.py out.wav  (fully synthesized, stereo)"""
import sys, wave
import numpy as np

SR, DUR = 44100, 28.0
N = int(SR * DUR)
rng = np.random.default_rng(1515)
T = dict(hook=0, hyd=2.0, aus=5.0, gabba=9.0, count=12.0, sheet=16.0, clash=19.0, nets=23.0, end=26.0)
BUS = {k: np.zeros((N, 2)) for k in ('drums', 'music', 'pads', 'fx')}
HITS = []          # big drum hits: the pads duck under them
BEAT = .5          # 120 bpm


def tv(d): return np.arange(max(1, int(d * SR))) / SR
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def smooth(x, k):
    k = max(1, int(k)); c = np.cumsum(np.concatenate([np.zeros(k), x]))
    return (c[k:] - c[:-k]) / k
def lp(x, hz): return smooth(smooth(x, SR / hz / 2), SR / hz / 2)[:len(x)]
def hp(x, hz): return x - lp(x, hz)
def noise(d): return rng.standard_normal(len(tv(d)))
def env(d, a=.005, r=.05):
    t = tv(d); return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)
def add(sig, at, gain=1.0, pan=0.0, bus='music', width=0.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if i >= N or j <= i or i < 0: return
    a = (pan + 1) * np.pi / 4
    s = sig[: j - i] * gain
    BUS[bus][i:j, 0] += s * np.cos(a) * 1.414
    BUS[bus][i:j, 1] += s * np.sin(a) * 1.414
    if width:
        d = int(.017 * SR); k = min(N, j + d)
        if i + d < k: BUS[bus][i + d:k, 1] += sig[: k - i - d] * gain * width; BUS[bus][i:j, 0] += 0
def saw(f, t, det=0.0, ph=0.0): return 2 * ((f * 2 ** (det / 12) * t + ph) % 1) - 1


# ============================ orchestra ============================
def ens(midis, d, cutoff=3200, a=.35, r=.8, seed=0, voices=6):
    """string ensemble: several players per note, each with its own tuning, vibrato rate and bow noise"""
    t = tv(d); s = np.zeros(len(t)); g = np.random.default_rng(seed + int(d * 10) + sum(midis))
    for m in midis:
        for v in range(voices):
            det = g.uniform(-.09, .09); rate = g.uniform(4.6, 5.8); ph0 = g.random()
            vib = 1 + .0035 * np.sin(2 * np.pi * rate * t + ph0 * 6) * np.minimum(1, t / .6)
            ph = np.cumsum(np.full(len(t), mtof(m) * 2 ** (det / 12)) * vib) / SR + ph0
            s += 2 * (ph % 1) - 1
    s = s / (voices * len(midis))
    s = lp(s, cutoff) * .8 + lp(s, 900) * .5 - lp(s, 120) * .6          # body, warmth, no mud
    bow = lp(hp(noise(d), 2500), 6000) * .04
    return (s + bow) * env(d, a, r) * .55
def spicc(midis, d=.2, bright=3800):
    """spiccato: short bounced bow strokes for the ostinato"""
    t = tv(d); s = np.zeros(len(t))
    for m in midis:
        for det in (-.07, 0, .07): s += saw(mtof(m), t, det, rng.random())
    s = lp(s / (3 * len(midis)), bright) - lp(s / (3 * len(midis)), 150) * .5
    return (s * np.exp(-t * 16) + lp(noise(d), 3000) * np.exp(-t * 120) * .08) * env(d, .004, .03) * .7
def cello(m, d, vol=1.0):
    t = tv(d); vib = 1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - .25) / .5, 0, 1)
    ph = np.cumsum(mtof(m) * vib) / SR
    x = (2 * (ph % 1) - 1) + .5 * (2 * ((ph * 1.002 + .3) % 1) - 1)
    body = lp(x, 1600) + (lp(x, 420) - lp(x, 160)) * 1.1
    return body * env(d, .14, .35) * .42 * vol
def piano(m, d, vel=1.0):
    t = tv(d); f0 = mtof(m); s = np.zeros(len(t))
    for h, a in ((1, 1), (2, .5), (3, .22), (4, .12), (5, .06), (6, .03), (7, .015)):
        for det in (-.0006, .0006):                                       # two strings per note: chorus shimmer
            s += a * .5 * np.sin(2 * np.pi * f0 * h * (1 + .0004 * h * h) * (1 + det) * t) * (np.exp(-t * (.45 + h * .5)) * .8 + np.exp(-t * (.12 + h * .08)) * .2)
    hammer = lp(noise(d), 2200) * np.exp(-t * 110) * .05 * vel
    return (s * vel ** 1.3 + hammer) * np.minimum(1, t / .004) * env(d, .002, .3) * .45
def brass(midis, d, swell=.12, bright=2400):
    t = tv(d); s = np.zeros(len(t))
    for m in midis:
        for det in (-.06, .0, .06): s += saw(mtof(m), t, det, rng.random())
    s = s / (3 * len(midis))
    k = np.minimum(1, t / swell)
    out = lp(s, 500) * (1 - k * .5) + lp(s, bright) * k
    return np.tanh(out * 2.2) * env(d, .04, .25) * .32
def choir(midis, d, a=.6, r=.9):
    t = tv(d); s = np.zeros(len(t))
    for m in midis:
        f0 = mtof(m)
        for voice, det in enumerate((-.004, 0, .004)):
            vib = (1 + det) * (1 + .004 * np.sin(2 * np.pi * (5.0 + voice * .3) * t))
            for h in range(1, 14):
                fh = f0 * h
                amp = np.exp(-((fh - 680) / 230) ** 2) + .7 * np.exp(-((fh - 1080) / 260) ** 2) + .3 * np.exp(-((fh - 2600) / 420) ** 2) + .1 / h
                s += amp * np.sin(2 * np.pi * fh * vib * t + voice)
    breath = lp(hp(noise(d), 1500), 5000) * .02
    return (s / (3 * len(midis)) * .2 + breath) * env(d, a, r)
def braam(root, d=2.2):
    """the trailer BRAAM: detuned low brass cluster, filter blooms open and closes, sub underneath"""
    t = tv(d); s = np.zeros(len(t))
    for m in (root - 24, root - 12, root - 5, root):
        for det in (-.12, -.04, .04, .12): s += saw(mtof(m), t, det, rng.random())
    s = np.tanh(s / 6 * 2.5)
    open_ = np.exp(-((t - .25) / .45) ** 2) * (t < .25) + np.exp(-(np.maximum(0, t - .25)) * 1.6) * (t >= .25)
    out = lp(s, 260) * (1 - open_) + lp(s, 2200) * open_
    sub = np.sin(2 * np.pi * mtof(root - 24) * t) * .6
    return (out * .9 + sub) * env(d, .03, .9) * .7
def harp(m, d=1.2):
    t = tv(d); f = mtof(m)
    return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) + .1 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 3.2) * env(d, .002, .2) * .3
def celesta(m, d=1.5):
    t = tv(d); f = mtof(m)
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * dk) for k, a, dk in ((1, 1, 2.2), (4, .3, 5), (8.1, .1, 9))) * .22


# ============================ percussion & design ============================
def taiko(g=1.0, pitch=52):
    t = tv(1.4); return (np.sin(2 * np.pi * np.cumsum(pitch + 75 * np.exp(-t * 14)) / SR) * np.exp(-t * 3.6) + lp(noise(1.4), 520) * np.exp(-t * 11) * 2.4) * g
def taiko_ens(g=1.0):
    out = np.zeros(int(1.5 * SR))
    for k, (o, p) in enumerate(((0, 50), (.009, 56), (.017, 46))):
        x = taiko(1.0 - k * .2, p); i = int(o * SR); out[i:i + len(x)] += x[: len(out) - i]
    return out * g * .6
def boom(d=2.6):
    t = tv(d); sub = np.sin(2 * np.pi * np.cumsum(28 + 70 * np.exp(-t * 6)) / SR) * np.exp(-t * 1.6)
    return np.tanh((sub * 1.4 + lp(noise(d), 200) * np.exp(-t * 5) * 3) * 1.2)
def impact(d=2.5):
    t = tv(d)
    sub = np.sin(2 * np.pi * np.cumsum(30 + 90 * np.exp(-t * 7)) / SR) * np.exp(-t * 2.2)
    body = lp(noise(d), 260) * np.exp(-t * 6) * 3.5
    air = hp(noise(d), 3000) * np.exp(-t * 3) * .35
    return np.tanh((sub * 1.2 + body + air) * 1.3)
def tom(m=43, g=1.0):
    t = tv(.8); return (np.sin(2 * np.pi * np.cumsum(mtof(m) * (1 + .5 * np.exp(-t * 16))) / SR) * np.exp(-t * 5) + lp(noise(.8), 1200) * np.exp(-t * 30) * .5) * g * .9
def snare(g=1.0):
    t = tv(.4); return (hp(noise(.4), 800) * np.exp(-t * 13) * .7 + np.sin(2 * np.pi * np.cumsum(200 * np.exp(-t * 8) + 150) / SR) * np.exp(-t * 20) * .5) * g
def roll(d, g=1.0):
    out = np.zeros(int((d + .4) * SR)); n = int(d * 22)
    for k in range(n):
        u = k / max(1, n - 1); at = d * (1 - (1 - u) ** 1.6); x = snare(.15 + .85 * u ** 2); i = int(at * SR); out[i:i + len(x)] += x[: len(out) - i] * .6
    return out * g
def crash(d=3.0):
    t = tv(d); return (hp(noise(d), 4000) * .6 + hp(noise(d), 9000) * .4) * np.exp(-t * 1.5) * .5
def riser(d, top=1.0):
    t = tv(d); n = noise(d); u = (t / d) ** 2
    s = lp(n, 900) * (1 - u) + hp(n, 2500) * u
    tone = sum(np.sin(2 * np.pi * np.cumsum(b * 2 ** (3 * t / d)) / SR) for b in (110, 165, 220)) * .1
    return (s * .6 + tone) * (t / d) ** 2.4 * top
def reverse_swell(d): return crash(d)[::-1] * 1.4
def whoosh(d=.5):
    t = tv(d); n = noise(d); return (smooth(n, 6) - smooth(n, 40)) * np.sin(np.pi * t / d) ** 2 * 2.0
def heartbeat(g=1.0):
    out = np.zeros(int(.7 * SR)); a = taiko(.55, 40)[: int(.45 * SR)]; out[:len(a)] += lp(a, 400); i = int(.18 * SR); out[i:i + len(a)] += lp(a, 400)[: len(out) - i] * .6
    return out * g
def crowd(d, swell=.4):
    t = tv(d); n = noise(d); b = smooth(n, 8) - smooth(n, 60)
    return b * (1 + .25 * np.sin(2 * np.pi * 2.3 * t)) * np.minimum(1, t / swell) * np.clip((d - t) / .9, 0, 1) * 2.0
def rain(d):
    n = noise(d); t = tv(d); return (hp(n, 3500) * .3 + (smooth(n, 4) - smooth(n, 40)) * .3) * np.minimum(1, t / .3)
def thunder(d=2.6):
    t = tv(d); n = noise(d); e = np.exp(-t * 1.3) * (1 + .8 * np.sin(2 * np.pi * 3.3 * t) ** 2)
    return lp(n, 180) * e * 3.2 * np.minimum(1, t / .05)
def wood_crack():
    t = tv(.5); return (hp(noise(.5), 1500) * np.exp(-t * 60) * 1.2 + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 40) * .6)
def stump_hit():
    t = tv(.6); return wood_crack()[: len(t)] + np.sin(2 * np.pi * 1450 * t[:len(wood_crack())]) * np.exp(-t[:len(wood_crack())] * 9) * .25
def clink():
    t = tv(.8); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dk) for f, dk in ((2300, 6), (3700, 9), (5900, 14))) * .2
def projector(d):
    """memory texture: 24 fps gate clicks + motor whirr"""
    out = np.zeros(len(tv(d))); click = hp(noise(.01), 2500) * np.exp(-tv(.01) * 600)
    for k in range(int(d * 24)):
        i = int(k / 24 * SR); out[i:i + len(click)] += click[: len(out) - i] * (.6 + .4 * rng.random())
    whirr = lp(noise(d), 300) * .25 * (1 + .3 * np.sin(2 * np.pi * 24 * tv(d)))
    return (out * .35 + whirr) * env(d, .3, .5)
def tick():
    t = tv(.04); return hp(noise(.04), 4000) * np.exp(-t * 200) * .5
def ui_bell(m=88):
    t = tv(1.2); f = mtof(m); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.4 * t)) * np.exp(-t * 4) * .3


# ============================ new voices ============================
def flute(m, d, vol=1.0):
    t = tv(d); vib = 1 + .005 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - .15) / .3, 0, 1)
    ph = np.cumsum(mtof(m) * vib) / SR
    tone = np.sin(2 * np.pi * ph) + .18 * np.sin(4 * np.pi * ph) + .06 * np.sin(6 * np.pi * ph)
    breath = lp(hp(noise(d), 1800), 6000) * .06 * (1 + .5 * np.exp(-t * 12))
    return (tone + breath) * env(d, .06, .18) * .32 * vol
def rotor(d, rate=11.0, vol=1.0):
    """helicopter blade chop: band-passed noise gated at the blade rate"""
    t = tv(d); n = lp(noise(d), 900) - lp(noise(d), 120) * .5
    gate = np.clip(np.sin(2 * np.pi * rate * t), 0, 1) ** 6
    return (n * gate * 2.4 + np.sin(2 * np.pi * 55 * t) * gate * .4) * env(d, .3, .3) * vol
def chime3():
    """station announcement chime: three soft bells, rising"""
    out = np.zeros(int(1.6 * SR))
    for k, m in enumerate((79, 83, 86)):
        x = celesta(m, 1.2) * 1.6 + harp(m - 12, 1.2) * .5; i = int(k * .16 * SR); out[i:i + len(x)] += x[: len(out) - i]
    return out
def horn(d=1.1):
    t = tv(d); s = sum(saw(mtof(m), t, 0, .3 * k) for k, m in enumerate((58, 61, 65)))
    return np.tanh(lp(s / 3, 1500) * 2) * env(d, .08, .35) * .35
def clack():
    t = tv(.08); return (hp(noise(.08), 1500) * np.exp(-t * 90) + np.sin(2 * np.pi * 320 * t) * np.exp(-t * 60) * .5) * .5
def rumble(d):
    t = tv(d); return lp(noise(d), 160) * 1.8 * env(d, .4, .6)
def punch():
    t = tv(.12); return hp(noise(.12), 1200) * np.exp(-t * 70) * .9 + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 40) * .6
def ding():
    t = tv(1.0); return (np.sin(2 * np.pi * 1318 * t) + .5 * np.sin(2 * np.pi * 1975 * t)) * np.exp(-t * 5) * .3
def clock():
    out = np.zeros(int(1.2 * SR))
    for k in range(3): x = tick(); i = int(k * .5 * SR); out[i:i + len(x)] += x[: len(out) - i] * 1.5
    return out
def pops(n=8):
    out = np.zeros(int(2.0 * SR))
    for k in range(n):
        t = tv(.4); x = hp(noise(.4), 2000) * np.exp(-t * 30) * .6 + lp(noise(.4), 300) * np.exp(-t * 12) * .8
        i = int(rng.uniform(0, 1.5) * SR); out[i:i + len(x)] += x[: len(out) - i]
    return out
def footsteps(d, rate=7.0):
    out = np.zeros(int(d * SR)); x = lp(noise(.08), 900) * np.exp(-tv(.08) * 40)
    for k in range(int(d * rate)): i = int(k / rate * SR); out[i:i + len(x)] += x[: len(out) - i] * .8
    return out

# ============================ harmony (D minor) ============================
Dm, Bb, F_, C_, Gm, A_, DM = [50, 53, 57], [46, 50, 53], [45, 48, 53], [48, 52, 55], [43, 46, 50], [45, 49, 52], [50, 54, 57]
ROOTS = {id(Dm): 38, id(Bb): 34, id(F_): 41, id(C_): 36, id(Gm): 31, id(A_): 33, id(DM): 38}
THEME = [(0, 74, 1), (1, 72, .5), (1.5, 70, .5), (2, 69, 1.5), (3.5, 65, .5),
         (4, 67, 1), (5, 69, 1), (6, 70, 1), (7, 69, 1),
         (8, 74, 1.5), (9.5, 72, .5), (10, 77, 1), (11, 76, 1), (12, 74, 2), (14, 73, 1), (15, 74, 1)]
def theme(start, inst, tr=0, frm=0, upto=16, gain=1.0, beat=BEAT, pan=0.0):
    for b, m, l in THEME:
        if b < frm or b >= upto: continue
        d = l * beat; at = start + (b - frm) * beat
        if inst == 'flute': add(flute(m + tr, d * 1.05 + .08), at, gain, pan, 'music', .4)
        elif inst == 'piano': add(piano(m + tr, d + 1.4, .85), at, gain, pan, 'music')
        elif inst == 'brass': add(brass([m + tr, m + tr - 12], d * 1.05, .06), at, gain, pan, 'music', .4)
        elif inst == 'strings': add(ens([m + tr, m + tr - 12], d * 1.1 + .2, 4800, .05, .25, seed=int(b * 2)), at, gain, pan, 'music', .5)
        elif inst == 'cello': add(cello(m + tr, d * 1.05 + .1), at, gain, pan, 'music', .4)
def pad(ch, at, d, vol=1.0, cutoff=2800):
    notes = ch + [ch[0] + 12]
    add(ens(notes, d, cutoff, .45, .9, seed=int(at * 10)), at, vol, -.25, 'pads', .6)
    add(ens(notes, d, cutoff, .45, .9, seed=int(at * 10) + 7), at, vol, .25, 'pads', .6)
def lowend(ch, at, d, vol=1.0):
    t = tv(d); m = ROOTS[id(ch)]
    add((np.sin(2 * np.pi * mtof(m) * t) + .2 * np.tanh(3 * np.sin(2 * np.pi * mtof(m) * 2 * t))) * env(d, .02, .2) * .45, at, vol, 0, 'music')
def epic_drums(start, end, vol=1.0, dense=1):
    tt = start
    while tt < end - 1e-6:
        for b, kind in ((0, 'T'), (1.5, 't'), (2, 'T'), (3, 's'), (3.5, 'tt')):
            at = tt + b * BEAT
            if at >= end: break
            if kind == 'T': add(taiko_ens(1.0), at, vol, 0, 'drums'); HITS.append(at)
            elif kind == 't': add(taiko(.6, 60), at, vol, -.3, 'drums')
            elif kind == 's' and dense >= 2: add(snare(1.0), at, vol * .7, .1, 'drums')
            elif kind == 'tt' and dense >= 2:
                add(tom(45, .7), at, vol, .4, 'drums'); add(tom(41, .8), at + BEAT / 4, vol, -.4, 'drums')
        tt += BEAT * 4
def buzz(d=.9):     # phone vibrating on a table
    t = tv(d); g = ((t * 2.2) % 1 < .55).astype(float)
    return lp(np.sign(np.sin(2 * np.pi * 150 * t)) * .5, 900) * g * env(d, .01, .05)
def scratch(d=.3):  # pen striking through a name
    return hp(noise(d), 2500) * env(d, .01, .05) * (.6 + .4 * np.sin(2 * np.pi * 14 * tv(d)))

# ============================ SCORE: one continuous piece ============================
Hy, Au, Ga, Co, Sh, Cl, Ne, En = (T[k] for k in ('hyd', 'aus', 'gabba', 'count', 'sheet', 'clash', 'nets', 'end'))
FZ, STAND = .85, Au + 2.6
IK = [(0, .85), (.8, .9), (1.0, .45), (2.0, .35), (4.8, .3), (STAND - .1, .3), (STAND + .2, .65), (Ga, .75), (Co, .8), (Co + 3.0, 1.0),
      (Sh - .2, .9), (Sh + .2, .3), (Cl - .2, .3), (Cl + .3, .7), (Cl + 2.3, .9), (Ne, .95), (Ne + 1.3, 1.0), (En, .9), (28, .8)]
def I(t): return float(np.interp(t, [p for p, _ in IK], [v for _, v in IK]))
CH = [(0, Dm), (FZ, Bb), (Hy, Dm), (Hy + 1.0, Bb), (Hy + 2.0, F_), (Au, Gm), (Au + 1.0, Dm), (Au + 2.0, A_), (STAND, Bb), (STAND + .7, C_),
      (Ga, Dm), (Ga + .75, Bb), (Ga + 1.5, F_), (Ga + 2.15, C_), (Co, Dm), (Co + .8, Bb), (Co + 1.6, F_), (Co + 2.4, C_), (Co + 3.0, A_),
      (Sh, Dm), (Sh + 1.0, Bb), (Sh + 1.7, Gm), (Sh + 2.5, A_), (Cl, Dm), (Cl + 1.0, Bb), (Cl + 2.0, Gm), (Cl + 3.0, A_),
      (Ne, Dm), (Ne + 1.0, Bb), (Ne + 1.7, C_), (Ne + 2.3, A_), (En, Dm), (En + .6, Bb), (En + 1.1, DM)]
for k, (at, ch) in enumerate(CH):
    nxt = CH[k + 1][0] if k + 1 < len(CH) else 28.4
    d = nxt - at
    pad(ch, at, d + .7, .45 + .6 * I(at), 1500 + 3300 * I(at))
    lowend(ch, at, d + .04, .5 + .6 * I(at))
    if I(at) > .6: add(choir([n + 12 for n in ch], d + .5, .3, .5), at, .2 + .5 * (I(at) - .6), 0, 'music', .5)
def chord_at(t):
    c = CH[0][1]
    for at, ch in CH:
        if at <= t + 1e-6: c = ch
    return c
# string ostinato, 8ths everywhere; quarters while the story is quiet (the call, the squad sheet)
tt = 0.0
while tt < 27.6:
    ch, k = chord_at(tt), int(round(tt / (BEAT / 2)))
    quiet = (FZ < tt < Hy) or (Au < tt < STAND) or (Sh + .2 < tt < Cl - .1)
    if not quiet or k % 2 == 0:
        m = (ch + [ch[0] + 12])[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + 12
        add(spicc([m], .22 if not quiet else .4), tt, (.22 + .5 * I(tt)) * (.55 if quiet else 1), (-1) ** k * .25, 'music')
    tt += BEAT / 2
# low pulse: soft kick on the beat through the calm parts, building into full trailer drums
tt, k = Hy, 0
while tt < Ga:
    if not (Au < tt < STAND): add(taiko(.45, 46), tt, .35 + .3 * I(tt), 0, 'drums')
    tt += BEAT * 2; k += 1
epic_drums(Ga, Sh - .1, .85, 2); epic_drums(Cl + .5, En, .9, 2); epic_drums(En + .45, 27.6, .9, 1)
for at in (Ga - .5, Co - .5, Ne - .5): add(roll(.5, .6), at, .5, 0, 'drums')
# the theme, one melody passed hand to hand
theme(Hy + .2, 'piano', 0, 0, 8, .6)                         # Hyderabad: simple piano
theme(Au + .3, 'cello', -12, 8, 14, .8, beat=.45)            # the call: cello
theme(STAND, 'strings', 0, 0, 4, .6, beat=.35)               # he stays: strings rise
theme(Ga, 'brass', 0, 0, 8, .8, beat=.38); theme(Ga, 'strings', 12, 0, 8, .45, beat=.38)
theme(Co, 'brass', 0, 8, 16, .85, beat=.38); theme(Co, 'strings', 12, 8, 16, .5, beat=.38)
theme(Sh + .3, 'piano', 0, 0, 7, .6, beat=.42)               # the squad sheet: piano alone
theme(Cl + .4, 'cello', -12, 0, 8, .75, beat=.4); theme(Cl + .4, 'brass', -24, 0, 8, .5, beat=.4)
theme(Ne, 'brass', 0, 8, 16, .95, beat=.36); theme(Ne, 'strings', 12, 8, 16, .6, beat=.36)

# ---- SFX & hits ----
add(crowd(1.0, .1), 0, .8, 0, 'fx', .5); add(heartbeat(.9), 0, .6, 0, 'drums')
add(crowd(.6, .05) * 1.5, .45, .9, 0, 'fx', .5); add(taiko_ens(1.1), .45, .9, 0, 'drums'); HITS.append(.45); add(crash(1.0), .45, .45, 0, 'drums')
add(reverse_swell(.4), FZ - .4, .5, 0, 'fx')
add(impact(1.8), FZ, 1.0, 0, 'fx'); add(boom(2.0), FZ, .9, 0, 'fx'); add(braam(45, 1.4), FZ + .02, .9, 0, 'music', .5); HITS.append(FZ)
add(punch(), FZ + .1, 1.0, 0, 'fx'); add(taiko_ens(1.2), FZ + .1, 1.0, 0, 'drums')
# Hyderabad
add(whoosh(.5), Hy - .05, .35, .3, 'fx'); add(horn(.9), Hy + .2, .45, .4, 'fx', .4); add(rumble(2.0), Hy, .4, -.2, 'fx'); add(crowd(2.8), Hy, .15, 0, 'fx')
add(brass([62, 65, 69], .4, .04), Hy + .7, .55, 0, 'music', .4)
# the call
add(buzz(1.0), Au + .3, .8, .4, 'fx'); add(ding(), Au + 1.3, .3, .4, 'fx')
add(riser(.8, .8), STAND - .8, .55, 0, 'fx'); add(impact(1.6), STAND, .85, 0, 'fx'); add(taiko_ens(1.1), STAND, .95, 0, 'drums'); HITS.append(STAND)
add(brass([62, 65, 70], .6, .04), STAND + .05, .8, 0, 'music', .4); add(taiko_ens(.9), STAND + .5, .8, 0, 'drums')
# Gabba five-for
for at in (.35, .7, 1.05, 1.4, 1.75): add(stump_hit(), Ga + at, .9, (-1) ** int(at * 10) * .4, 'fx'); add(crowd(.6, .05), Ga + at + .05, .6, 0, 'fx', .5)
add(brass([62, 65, 69, 74], .9, .04), Ga + 1.85, .9, 0, 'music', .5); add(crash(2.0), Ga + 1.85, .5, 0, 'drums')
add(choir([62, 65, 69, 74], 1.2, .2, .6), Ga + 2.15, .6, 0, 'music', .5)
for k in range(6): add(celesta(86 + [0, 3, 7, 12][k % 4]), Ga + 2.2 + k * .1, .3, (-1) ** k * .5, 'music')
# the count
for b in range(8): add(stump_hit(), Co + b * .4 + .1, .7, (-1) ** b * .5, 'fx')
add(riser(2.8, 1.0), Co + .2, .5, 0, 'fx'); add(crowd(3.0), Co, .5, 0, 'fx', .5)
add(impact(2.0), Co + 3.0, 1.0, 0, 'fx'); add(braam(50, 1.6), Co + 3.0, .9, 0, 'music', .5); add(crash(2.4), Co + 3.0, .6, 0, 'drums')
add(crowd(1.2, .05) * 1.6, Co + 3.05, 1.0, 0, 'fx', .5); add(pops(6), Co + 3.2, .45, 0, 'fx', .5)
# the squad sheet
add(whoosh(.4), Sh, .5, 0, 'fx'); add(scratch(.3), Sh + .7, .8, -.2, 'fx'); add(boom(1.6), Sh + .95, .7, 0, 'fx'); add(heartbeat(.9), Sh + 1.0, .6, 0, 'drums')
add(rain(2.6), Sh + 1.65, .55, 0, 'fx', .6); add(thunder(2.0), Sh + 1.7, .55, 0, 'fx', .5); add(clink(), Sh + 2.1, .5, .4, 'fx')
# the clash
add(thunder(2.2), Cl + .1, .8, 0, 'fx', .5); add(impact(1.2), Cl + .15, .7, -.4, 'fx'); add(impact(1.2), Cl + 1.15, .7, .4, 'fx')
add(riser(1.0, .9), Cl + 1.3, .5, 0, 'fx'); add(boom(1.8), Cl + 2.3, .9, 0, 'fx'); add(braam(45, 1.4), Cl + 2.3, .85, 0, 'music', .5); add(crash(1.8), Cl + 2.3, .5, 0, 'drums'); HITS.append(Cl + 2.3)
# night nets
add(footsteps(1.1, 6), Ne, .7, 0, 'fx'); add(whoosh(.4), Ne + .8, .5, 0, 'fx')
add(stump_hit(), Ne + 1.25, 1.0, 0, 'fx'); add(impact(1.6), Ne + 1.25, .9, 0, 'fx'); add(taiko_ens(1.2), Ne + 1.25, 1.0, 0, 'drums'); HITS.append(Ne + 1.25)
add(braam(50, 1.6), Ne + 1.85, .9, 0, 'music', .5); add(brass([62, 65, 69, 74], .9, .04), Ne + 1.85, .9, 0, 'music', .5); add(crash(2.0), Ne + 1.85, .5, 0, 'drums')
# the question
S = En + .05
for at, ch in ((S, [62, 65, 69]), (En + .25, [58, 62, 65]), (En + .4, [62, 66, 69])): add(brass(ch, .5, .04), at, .85, 0, 'music', .4); add(taiko_ens(1.0), at, .95, 0, 'drums'); HITS.append(at)
add(impact(2.0), S, .8, 0, 'fx'); add(choir([62, 66, 69, 74], 2.2, .1, .9), En + .45, .7, 0, 'music', .5)
add(ding(), En + 1.0, .45, 0, 'fx'); add(boom(2.0), En + 1.1, .5, 0, 'fx')

# ============================ MIX ============================
t_all = np.arange(N) / SR
pump = np.ones(N)
for tk in HITS:
    i = int(tk * SR); j = min(N, i + int(.35 * SR))
    if 0 <= i < N: pump[i:j] = np.minimum(pump[i:j], 1 - .45 * np.exp(-(t_all[i:j] - tk) / .12))
BUS['pads'] *= pump[:, None]

def ir(seed, rt, bright):
    r = np.random.default_rng(seed); t = tv(rt)
    x = r.standard_normal(len(t)) * np.exp(-t * 6.9 / rt); x = lp(x, bright); x[: int(.02 * SR)] = 0
    return x / np.sqrt((x ** 2).sum())
def conv(x, h):
    n = len(x) + len(h); nf = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(h, nf), nf)[: len(x)]
def verb(x, rt, bright, wet, s1=11, s2=12):
    l, r = conv(x[:, 0], ir(s1, rt, bright)), conv(x[:, 1], ir(s2, rt, bright))
    return x + np.stack([l, r], 1) * wet

drums = verb(BUS['drums'], 1.6, 5000, .22, 21, 22)                # big hall for the taikos
music = verb(BUS['music'], 3.2, 6000, .42) + verb(BUS['pads'], 3.0, 5000, .35, 13, 14)
fx = verb(BUS['fx'], 1.8, 7000, .25, 31, 32)
def shelf(x, hz, g):   # low shelf: g < 1 cuts below hz
    return x + (g - 1) * np.stack([lp(x[:, 0], hz), lp(x[:, 1], hz)], 1)
def presence(x, lo, hi, g):
    b = np.stack([lp(x[:, 0], hi) - lp(x[:, 0], lo), lp(x[:, 1], hi) - lp(x[:, 1], lo)], 1); return x + (g - 1) * b
drums = shelf(drums, 85, .55); fx = shelf(fx, 85, .6); music = shelf(music, 70, .7)
music = presence(music, 900, 4500, 1.6)
mix = drums * .95 + music * 1.25 + fx * .75
lvl = np.sqrt(smooth(mix.mean(1) ** 2, .03 * SR)[:N] + 1e-9)
thr = np.percentile(lvl, 55)
gain = np.where(lvl > thr, (lvl / thr) ** (1 / 3 - 1), 1.0)
gain = smooth(gain, .012 * SR)[:N]
mix *= gain[:, None]
mix = mix + .14 * np.stack([hp(mix[:, 0], 7500), hp(mix[:, 1], 7500)], 1)        # air
fi, fo = int(.02 * SR), int(1.2 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]; mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
pk = np.percentile(np.abs(mix), 99.95)
mix = np.tanh(mix / pk * 1.3) / np.tanh(1.3)
mix = mix / np.max(np.abs(mix)) * .89
from numpy.lib.stride_tricks import sliding_window_view
W = int(.005 * SR); pk = np.abs(mix).max(1); pk = np.pad(pk, (W // 2, W - W // 2 - 1), mode='edge')
e = sliding_window_view(pk, W).max(1)
g = np.minimum(1.0, .7 / (e + 1e-9)); g = np.pad(g, (W // 2, W - W // 2 - 1), mode='edge'); g = sliding_window_view(g, W).min(1)
g = smooth(g, int(.004 * SR))[:N]
mix = mix * g[:, None] / .7 * .62
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("wrote", sys.argv[1])
