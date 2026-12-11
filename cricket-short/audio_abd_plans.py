"""Score for "PLAN A TO PLAN Z" (ABD, 30 s): a crash on frame 1 and glass shattering as the six bursts through the
whiteboard at the viewer; marker squeaks for each plan, a SIX hit and a buzzer cross-out each time, a comic panic flip,
a heartbeat build to ball 31, a big drop, then a warm, clapping finale.  Usage: python3 audio_abd_plans.py out.wav"""
import sys, wave
import numpy as np

SR, DUR = 44100, 30.0
N = int(SR * DUR)
rng = np.random.default_rng(1919)
BUS = {k: np.zeros((N, 2)) for k in ('drums', 'music', 'pads', 'fx')}
HITS = []          # story times          # big drum hits: the pads duck under them
BEAT = .5          # 120 bpm
# pacing (same table as sachin.html): story seconds -> real seconds. Every add() takes STORY time.
_WR = [0, 100]
_WS = [0, 100]
def W(s): return float(np.interp(s, _WS, _WR, right=_WR[-1] + (s - 33.0)))
def Wi(r): return float(np.interp(r, _WR, _WS, right=33.0 + (r - _WR[-1])))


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
    at = W(at)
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
        beat2 = beat * 1.3; d = l * beat2; at = Wi(W(start) + (b - frm) * beat2)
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
    tt, end = W(start), W(end)
    while tt < end - 1e-6:
        for b, kind in ((0, 'T'), (1.5, 't'), (2, 'T'), (3, 's'), (3.5, 'tt')):
            at = tt + b * BEAT
            if at >= end: break
            at = Wi(at)
            if kind == 'T': add(taiko_ens(1.0), at, vol, 0, 'drums'); HITS.append(at)
            elif kind == 't': add(taiko(.6, 60), at, vol, -.3, 'drums')
            elif kind == 's' and dense >= 2: add(snare(1.0), at, vol * .7, .1, 'drums')
            elif kind == 'tt' and dense >= 2:
                add(tom(45, .7), at, vol, .4, 'drums'); add(tom(41, .8), Wi(W(at) + BEAT / 4), vol, -.4, 'drums')
        tt += BEAT * 4
def buzz(d=.9):     # phone vibrating on a table
    t = tv(d); g = ((t * 2.2) % 1 < .55).astype(float)
    return lp(np.sign(np.sin(2 * np.pi * 150 * t)) * .5, 900) * g * env(d, .01, .05)
def scratch(d=.3):  # pen striking through a name
    return hp(noise(d), 2500) * env(d, .01, .05) * (.6 + .4 * np.sin(2 * np.pi * 14 * tv(d)))


# ============================ comedy & story SFX ============================
def pizz(m, d=.5, vel=1.0):
    t = tv(d); f = mtof(m)
    s = sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (6 + h * 3)) for h, a in ((1, 1), (2, .45), (3, .2), (4, .08)))
    return (s + lp(noise(d), 1800) * np.exp(-t * 200) * .15) * np.minimum(1, t / .002) * .45 * vel
def bassoon(m, d):
    t = tv(d); ph = np.cumsum(np.full(len(t), mtof(m))) / SR
    x = np.sign(np.sin(2 * np.pi * ph)) * .5 + (2 * (ph % 1) - 1) * .5
    return lp(x, 900) * env(d, .03, .08) * .3
def zip_rip(d=.4):
    t = tv(d); rate = 60 + 260 * t / d; g = (np.sin(2 * np.pi * np.cumsum(rate) / SR) > .3).astype(float)
    return hp(noise(d), 1800) * g * env(d, .01, .06) * .9
def pop():
    t = tv(.35); return np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 18) + 140) / SR) * np.exp(-t * 14) * .8 + hp(noise(.35), 2000) * np.exp(-t * 80) * .5
def boing(d=.6):
    t = tv(d); return np.sin(2 * np.pi * np.cumsum(220 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)) / SR) * np.exp(-t * 5) * .5
def phone_ring(d=1.7):
    t = tv(d); on = ((t * 2.5) % 2 >= 1).astype(float); on = smooth(on, .01 * SR)[:len(t)]
    bell = (np.sin(2 * np.pi * 1180 * t) + .7 * np.sin(2 * np.pi * 1420 * t)) * (np.sin(2 * np.pi * 22 * t) > 0)
    return lp(bell, 4000) * on * .3
def mwah():
    t = tv(.45); f = 300 + 300 * np.exp(-t * 8)
    v = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-((t - .12) / .1) ** 2)
    smack = hp(noise(.45), 1500) * np.exp(-t * 90) * .8
    return (lp(v, 1400) * .6 + smack) * .8
def thud():
    t = tv(.7); return np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-t * 20)) / SR) * np.exp(-t * 8) + lp(noise(.7), 600) * np.exp(-t * 25) * .8
def clatter():
    out = np.zeros(int(.8 * SR))
    for k, (at, g) in enumerate(((0, 1), (.13, .6), (.22, .35), (.28, .2))):
        x = wood_crack() * g; i = int(at * SR); out[i:i + len(x)] += x[: len(out) - i]
    return out
def page_flip():
    t = tv(.3); return hp(lp(noise(.3), 6000), 1200) * np.sin(np.pi * t / .3) ** 2 * .6
def bat_crack():
    t = tv(.6); return (hp(noise(.6), 1200) * np.exp(-t * 70) * 1.4 + np.sin(2 * np.pi * 1250 * t) * np.exp(-t * 30) * .7 + np.sin(2 * np.pi * 620 * t) * np.exp(-t * 18) * .4)
def firework(g=1.0):
    t = tv(1.6); return (lp(noise(1.6), 300) * np.exp(-t * 9) * 2 + hp(noise(1.6), 3000) * np.exp(-t * 2.2) * (np.random.default_rng(int(g * 99)).random(len(t)) > .985) * 2.5) * g
def fire_whoosh(d=1.2):
    t = tv(d); n = noise(d); return (lp(n, 700) * 1.4 + lp(n, 2500) * .4) * np.minimum(1, t / .08) * np.exp(-t * 1.2) * 1.2
def flick():
    t = tv(.05); return np.sin(2 * np.pi * 120 * t) * np.exp(-t * 60) * .6 + hp(noise(.05), 3000) * np.exp(-t * 150) * .3


def slap():
    t = tv(.2); return lp(noise(.2), 3000) * np.exp(-t * 40) * 1.2 + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 35) * .4
def engine(d):
    t = tv(d); return lp(noise(d), 200) * (1 + .5 * np.sin(2 * np.pi * 28 * t)) * 1.6 * env(d, .2, .6)
def bus_horn(d=.5):
    t = tv(d); return np.tanh(lp(saw(311, t) + saw(370, t), 1800) * 1.5) * env(d, .02, .1) * .3
def ringtone(d):
    out = np.zeros(int(d * SR))
    for k in range(int(d / .18)):
        m = [88, 91, 95, 91][k % 4]; t = tv(.15); x = np.sign(np.sin(2 * np.pi * mtof(m) * t)) * env(.15, .005, .03) * .12
        i = int(k * .18 * SR); out[i:i + len(x)] += x[: len(out) - i]
    return out + buzz(d) * .5
def ping():
    t = tv(1.0); return (np.sin(2 * np.pi * 2600 * t) + .5 * np.sin(2 * np.pi * 4100 * t)) * np.exp(-t * 6) * .3
def crickets(d):
    t = tv(d); g = (np.sin(2 * np.pi * 4.5 * t) > .6) * (np.sin(2 * np.pi * 55 * t) > 0)
    return np.sin(2 * np.pi * 4300 * t) * g * env(d, .2, .3) * .15
def wahwah():
    out = np.zeros(int(2.0 * SR))
    for k, m in enumerate((55, 54, 53)):
        x = bassoon(m, .35 if k < 2 else .8); i = int(k * .3 * SR); out[i:i + len(x)] += x[: len(out) - i]
    return out
def peel():
    t = tv(.35); return hp(noise(.35), 2500) * (np.random.default_rng(3).random(len(t)) > .7) * np.sin(np.pi * t / .35) * .8

D_, G_, A7, Bm = [50, 54, 57], [43, 47, 50], [45, 49, 52, 55], [47, 50, 54]
ROOTS.update({id(D_): 38, id(G_): 31, id(A7): 33, id(Bm): 35})
def tape_rewind(d=1.0):   # tape whizzing backwards: chirpy high sweep + hiss
    t = tv(d); f = 900 + 1800 * (t / d) + 300 * np.sin(2 * np.pi * 23 * t)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .25 + hp(noise(d), 3000) * .3) * env(d, .02, .08)
def boo_crowd(d):   # a crowd booing: many low vowel drones
    t = tv(d); out = np.zeros(len(t)); r = np.random.default_rng(5)
    for k in range(14):
        f0 = 100 + r.random() * 70; vib = 1 + .03 * np.sin(2 * np.pi * (3 + r.random() * 3) * t + r.random() * 6)
        out += lp(saw(f0, t * vib), 500 + r.random() * 200) * (.6 + .4 * np.sin(2 * np.pi * (.4 + r.random() * .5) * t + r.random() * 6))
    return out / 14 * env(d, .4, .6) * 1.6 + lp(noise(d), 900) * .25 * env(d, .4, .6)
def clank():   # a stadium floodlight bank slamming on
    t = tv(1.2); return (lp(noise(1.2), 400) * np.exp(-t * 18) * 1.5 + np.sin(2 * np.pi * 55 * t) * np.exp(-t * 6) * .8 + hp(noise(1.2), 4000) * np.exp(-t * 3) * .12)
def rec_scratch(d=.45):   # DJ record scratch: noise swept fast up then down
    t = tv(d); f = 300 + 2600 * np.abs(np.sin(np.pi * t / d * 2)) ** 1.5
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * .4
    return (hp(noise(d), 900) * .5 + tone) * (np.abs(np.sin(np.pi * t / d * 2)) ** .5) * env(d, .005, .04)
def powerup(d=.9):
    t = tv(d); sw = np.sin(2 * np.pi * np.cumsum(200 + 1400 * (t / d) ** 2) / SR) * .35 * (t / d)
    return sw + lp(noise(d), 1500) * (t / d) ** 3 * 1.2
def sting(ch, g=1.0): return brass(ch, .28, .02) * g
def whistle_down(d=2.0):   # cartoon falling whistle
    t = tv(d); return np.sin(2 * np.pi * np.cumsum(1800 - 1100 * t / d) / SR) * env(d, .05, .2) * .25
def wind(d, g=1.0):
    t = tv(d); n = noise(d); return (lp(n, 500) * 1.2 + hp(lp(n, 3000), 800) * (.6 + .4 * np.sin(2 * np.pi * 1.3 * t))) * env(d, .2, .4) * g
def creak(d=.5):
    t = tv(d); return lp(np.sign(np.sin(2 * np.pi * np.cumsum(60 + 30 * np.sin(2 * np.pi * 3 * t)) / SR)) * .3, 1200) * env(d, .05, .1)
def flap(n=6):
    out = np.zeros(int(n * .09 * SR) + 4000)
    for k in range(n): x = lp(noise(.06), 900) * env(.06, .005, .03); i = int(k * .09 * SR); out[i:i + len(x)] += x
    return out

Hk, Rm, PA, PB, PC, Fl, Bd, Tw, Cd, En = 0, 2, 3.6, 6.2, 8.6, 11, 14, 19.5, 23, 26.5
def squeak(d=.6, seed=0):   # whiteboard marker: squeaky bursts of a narrow-band rub
    r = np.random.default_rng(40 + seed); out = np.zeros(int(d * SR)); t0 = 0
    while t0 < d - .08:
        L = .05 + r.random() * .12; t = tv(L); f = 1700 + 900 * r.random() + 500 * np.sin(2 * np.pi * (4 + r.random() * 6) * t)
        x = (np.sin(2 * np.pi * np.cumsum(f) / SR) * .15 + hp(lp(noise(L), 5000), 2500) * .5) * env(L, .01, .02)
        i = int(t0 * SR); out[i:i + len(x)] += x[: len(out) - i]; t0 += L + r.random() * .05
    return out
def glass(d=1.6):   # shattering: bright noise bursts plus tinkling partials
    t = tv(d); r = np.random.default_rng(9); out = hp(noise(d), 3000) * np.exp(-t * 5) * 1.2
    for k in range(40):
        at = r.random() ** 2 * d * .8; f = 2500 + r.random() * 5000; L = .12; tt = tv(L); i = int(at * SR)
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 40) * .25; out[i:i + len(x)] += x[: len(out) - i]
    return out
def xbuzz(d=.35):   # game-show wrong-answer buzzer
    t = tv(d); return np.tanh(3 * (saw(110, t) + saw(116, t) * .7)) * env(d, .005, .05) * .35
def clap_loop(a, b, g=.6):
    rt, r = a, np.random.default_rng(77)
    while rt < b:
        for k in range(6): add(slap() * .5, rt + r.random() * .04, g * (.4 + .4 * r.random()), r.random() * 1.2 - .6, 'fx')
        rt += .38

# ===== NEW STYLE: premium sporty anthem (128 bpm): 808 kicks, claps, hats, supersaw stabs, pluck lead =====
BEAT = 60 / 128
KICKS = []
def supersaw(m, d, det=.18, n=7, ph=0):
    t = tv(d); x = np.zeros(len(t))
    for k in range(n): x += saw(mtof(m), t, det * (k - (n - 1) / 2) / ((n - 1) / 2), (k * .37 + ph) % 1)
    return x / n
def kick808(g=1.0):
    t = tv(.45); f = 45 + 110 * np.exp(-t * 28)
    return (np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 7) + hp(noise(.45), 3000) * np.exp(-t * 300) * .5) * g
def clapS(g=1.0):
    d = .3; t = tv(d); n = hp(lp(noise(d), 4000), 900); e = np.zeros(len(t))
    for k, o in enumerate((0, .012, .024)): e += (t >= o) * np.exp(-np.maximum(t - o, 0) * (90 if k < 2 else 16))
    return n * e * .8 * g
def hatS(op=False):
    d = .25 if op else .05; t = tv(d); return hp(noise(d), 7500) * np.exp(-t * (14 if op else 90)) * .5
def stab(ch, d=.2):
    x = sum(supersaw(m + 12, d) for m in ch[:3]) / 3; t = tv(d)
    return lp(x, 4200) * np.exp(-t * 9) * 1.1
def pluck(m, d):
    t = tv(d); x = saw(mtof(m), t) * .6 + np.sign(np.sin(2 * np.pi * mtof(m) * t)) * .3 + np.sin(2 * np.pi * mtof(m) * 2 * t) * .2
    return (lp(x, 5000) * .6 + lp(x, 1200) * .4) * np.exp(-t * 5) * env(d, .003, .05)
def pad(ch, at, d, vol=1.0, cutoff=2800):
    x = sum(supersaw(m, d + .1, .14, 5, i * .2) for i, m in enumerate(ch + [ch[0] + 12])) / 4
    x = lp(x, min(cutoff, 3400)) * env(d + .1, .25, .5)
    add(x, at, vol * .55, -.3, 'pads', .6); add(x[::-1][::-1], at + .012, vol * .55, .3, 'pads', .6)
def theme(start, inst, tr=0, frm=0, upto=16, gain=1.0, beat=BEAT, pan=0.0):
    for b, m, l in THEME:
        if b < frm or b >= upto: continue
        d = l * beat * 1.3; at = start + (b - frm) * beat * 1.3
        if inst in ('brass', 'strings'): dd = d * 1.05 + .05; add(lp(supersaw(m + tr, dd, .12, 5), 5200) * env(dd, .01, .12) * .9, at, gain * .8, pan, 'music', .5)
        else: add(pluck(m + tr + 12, d + .4), at, gain * .9, pan, 'music', .3)
def taiko_ens(g=1.0):   # the "big hit" becomes an 808 + clap stack with a sub tail
    t = tv(1.2); sub = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t * 12)) / SR) * np.exp(-t * 2.5) * .9
    x = sub; k = kick808(1.0); x[:len(k)] += k; c = clapS(1.0); x[:len(c)] += c * .8
    return x * g
def braam(root, d=2.2):  # sub drop: distorted 808 sliding down an octave
    t = tv(d); f = mtof(root + 12) * 2 ** (-t / d * 1.2)
    return np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(d, .005, .6) * .7 + lp(noise(d), 300) * env(d, .005, .3) * .3
def epic_drums(start, end, vol=1.0, dense=1): pass   # the continuous groove (below) carries the drums
IK = [(0, 1.0), (Rm, .35), (PA, .55), (PA + .7, .8), (PB, .6), (PB + .7, .85), (PC, .65), (PC + .7, .9), (Fl, .7), (Bd, .3), (Bd + 1.6, .6), (Bd + 2.5, 1.0), (Tw, .75), (Tw + 1.8, 1.0), (Cd, .6), (En, .9), (30, .8)]
def I(t): return float(np.interp(t, [p for p, _ in IK], [v for _, v in IK]))
CH = [(0, Dm), (1, Bb), (Rm, Dm), (Rm + 1, A_), (PA, Dm), (PA + .7, Bb), (PA + 1.9, A_), (PB, Dm), (PB + .7, Bb), (PB + 1.9, C_), (PC, Dm), (PC + .7, Gm), (PC + 1.9, A_),
      (Fl, Dm), (Fl + .8, Bb), (Fl + 1.6, F_), (Fl + 2.4, C_), (Bd, Dm), (Bd + 1.6, Bb), (Bd + 2.5, D_), (Bd + 3.5, G_), (Bd + 4.5, A_),
      (Tw, D_), (Tw + 1.0, G_), (Tw + 1.8, D_), (Tw + 2.8, A_), (Cd, Bm), (Cd + 1.2, G_), (Cd + 2.4, A_), (En, D_), (En + 1.2, G_), (En + 2.2, D_)]
for k, (at, ch) in enumerate(CH):
    nxt = CH[k + 1][0] if k + 1 < len(CH) else 30.4
    d = nxt - at
    pad(ch[:3], at, d + .8, .3 + .6 * I(at), 1200 + 3600 * I(at))
    if not (Bd <= at < Bd + 1.6): lowend(ch, at, d + .04, .3 + .6 * I(at))
    if I(at) > .85: add(choir([n + 12 for n in ch[:3]], d + .5, .3, .5), at, .15 + .5 * (I(at) - .6), 0, 'music', .5)
def chord_at(t):
    c = CH[0][1]
    for at, ch in CH:
        if at <= t + 1e-6: c = ch
    return c
def hype_bass(a, b, vol=.5):
    rt, k = a, 0
    while rt < b - 1e-6:
        m = ROOTS[id(chord_at(rt))] + (12 if k % 2 else 0); tt = tv(.22)
        x = np.tanh(2.5 * (saw(mtof(m), tt) * .6 + np.sin(2 * np.pi * mtof(m) * tt))) * env(.22, .005, .08) * .35
        add(lp(x, 1400), rt, vol, 0, 'music'); rt += BEAT / 2; k += 1
def spiccs(a, b, g=.4):
    rt = a
    while rt < b:
        ch, k = chord_at(rt), int(round(rt / (BEAT / 2))); m = (ch[:3] + [ch[0] + 12])[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + 12
        add(spicc([m], .2), rt, g, (-1) ** k * .25, 'music'); rt += BEAT / 2

def spiccs(a, b, g=.4):   # 16th-note pluck arp
    rt = a
    while rt < b:
        ch, k = chord_at(rt), int(round(rt / (BEAT / 4))); m = (ch[:3] + [ch[0] + 12])[[0, 1, 2, 3, 2, 1, 3, 2][k % 8]] + 12
        add(pluck(m, .25), rt, g * .8, (-1) ** k * .35, 'music'); rt += BEAT / 4
def groove(a, b):
    k = int(np.ceil(a / (BEAT / 4)))
    while k * BEAT / 4 < b:
        at = k * BEAT / 4; lv = I(at); q = k % 16
        quiet = Bd <= at < Bd + 2.5
        dense = 0 if quiet else 2 if lv > .78 else 1 if lv > .45 else 0
        if not quiet:
            if q % 4 == 0 and (dense >= 1 or q % 8 == 0): add(kick808(), at, .95 * (.6 + .4 * lv), 0, 'drums'); KICKS.append(at)
            if q in (4, 12) and dense >= 1: add(clapS(), at, .7, .05, 'drums')
            if dense >= 2 and q in (3, 7, 10, 14): add(stab(chord_at(at)), at, .45 * lv, (-1) ** q * .3, 'music', .4)
            if dense >= 2 and q % 8 == 6: add(hatS(True), at, .35, .3, 'drums')
        if q % 2 == 0 or dense >= 2: add(hatS(), at, (.3 if q % 4 == 2 else .16) * (.5 + .5 * lv), -.25, 'drums')
        k += 1
groove(0, 29.6)
# 1 HOOK — the alien craft swoops in on frame 1, the landing beam hums, the #17 jersey comes down, ABD materialises
def ufo_warble(d):   # sci-fi theremin warble with a sweeping ring-mod shimmer
    t = tv(d); f = 520 + 260 * np.sin(2 * np.pi * 5.5 * t) + 400 * (1 - t / d)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (.6 + .4 * np.sin(2 * np.pi * 37 * t))
    return x * env(d, .01, .2) * .45
def beam_hum(d):     # tractor beam: a detuned low drone with rising shimmer
    t = tv(d); x = saw(55, t) * .3 + saw(55.7, t) * .3 + np.sin(2 * np.pi * 110 * t) * .4
    return lp(x, 900) * env(d, .15, .3) * .6 + hp(noise(d), 5000) * (t / d) * .15 * env(d, .1, .3)
add(crash(2.0), 0, .8, 0, 'drums'); add(taiko_ens(1.3), 0, 1.0, 0, 'drums'); add(braam(38, 1.6), 0, .9, 0, 'music', .5); add(impact(1.6), 0, .9, 0, 'fx'); HITS.append(0)
add(whoosh(.6), 0, 1.1, .5, 'fx'); add(ufo_warble(1.4), 0, .9, .3, 'fx'); add(crowd(1.4, .05) * 1.5, 0, .5, 0, 'fx', .5)
add(beam_hum(1.5), .4, 1.0, 0, 'fx'); add(powerup(.95), .45, .8, 0, 'fx'); add(riser(.9, 1.0), .45, .6, 0, 'fx')
for k, m in enumerate((86, 90, 93, 98)): add(celesta(m, 1.0), .55 + k * .18, .4, (-1) ** k * .3, 'music')
add(impact(2.0), 1.35, 1.1, 0, 'fx'); add(taiko_ens(1.2), 1.35, 1.0, 0, 'drums'); add(sting([62, 66, 69, 74]), 1.37, .7, 0, 'music', .4); HITS.append(1.35)
add(crowd(.8, .05) * 1.8, 1.4, .7, 0, 'fx', .5); add(whoosh(.4), 1.9, .6, 0, 'fx')
# 2 THE ROOM — tense pulse, nervous sweat
add(whoosh(.4), Rm - .05, .5, 0, 'fx'); theme(Rm + .1, 'flute', 0, 0, 4, .5, beat=.3); add(heartbeat(.6), Rm + .6, .5, 0, 'drums')
# 3-5 PLANS A, B, C
for k, P in enumerate((PA, PB, PC)):
    add(squeak(.6, k), P + .05, .7, .2, 'fx'); theme(P + .05, 'flute', 0, 2 * k, 2 * k + 2, .45, beat=.3)
    add(whoosh(.4), P + .6, .7, 0, 'fx'); epic_drums(P + .7, P + 1.9, .6 + .1 * k, 1); spiccs(P + .7, P + 1.9, .3)
    C = P + .7 + .75 * 1.0 + .03
    add(reverse_swell(.4), C - .4, .5, 0, 'fx'); add(bat_crack(), C, 1.4, 0, 'fx'); add(impact(1.4), C, .8, 0, 'fx'); add(taiko_ens(1.1), C, .9, 0, 'drums'); HITS.append(C)
    add(crowd(1.2, .05) * 1.6, C + .05, .8, 0, 'fx', .5); add(sting([62, 65, 69]), C + .1, .5, 0, 'music', .4)
    add(whoosh(.3), P + 1.85, .5, 0, 'fx'); add(squeak(.2, k + 5), P + 1.95, .8, 0, 'fx'); add(xbuzz(), P + 2.0, .9, 0, 'fx')
    if k == 2: add(pop(), PC + 2.1, .6, 0, 'fx'); add(ding(), PC + 2.15, .5, 0, 'fx')
    else: add(wahwah(), P + 2.1, .45, 0, 'fx')
# 6 PANIC FLIP — frantic squeaks + buzzers, then the bucket fan
for i in range(10):
    at = Fl + i * .16; add(squeak(.08, i + 10), at, .6, (-1) ** i * .3, 'fx'); add(xbuzz(.1), at + .08, .35, 0, 'fx')
spiccs(Fl, Fl + 1.6, .35); epic_drums(Fl, Fl + 1.6, .7, 2)
add(whoosh(.4), Fl + 1.55, .6, 0, 'fx')
for dt in (.2, .55, .9): add(clank() * .4, Fl + 1.6 + dt, .5, 0, 'fx'); add(boing(.3), Fl + 1.6 + dt, .35, 0, 'fx')
add(crowd(1.4, .2), Fl + 1.6, .6, 0, 'fx', .5); theme(Fl + 1.65, 'flute', 12, 0, 4, .4, beat=.25)
# 7 BUILD — slow marker, heartbeat, the counter ticks, BALL 31 hit-stop
add(squeak(1.2, 30), Bd + .15, .5, 0, 'fx')
t_ = tv(1.6); add(np.sin(2 * np.pi * mtof(38) * t_) * env(1.6, .3, .3) * .2, Bd, 1.0, 0, 'music')
rt, gap = Bd + .2, .6
while rt < Bd + 2.45:
    add(heartbeat(1.0), rt, .8, 0, 'drums'); rt += gap; gap = max(.18, gap * .85)
for at in (Bd + .4, Bd + 1.0, Bd + 1.6): add(ui_bell(88), at, .5, 0, 'fx'); add(taiko_ens(.9), at, .6, 0, 'drums')
add(riser(1.5, 1.0), Bd + 1.0, .7, 0, 'fx'); add(reverse_swell(.8), Bd + 1.7, .9, 0, 'fx')
C31 = Bd + 1.6 + .9 + .05
add(bat_crack(), C31, 1.6, 0, 'fx'); add(impact(2.4), C31, 1.2, 0, 'fx'); add(crash(2.6), C31, .8, 0, 'drums'); add(braam(38, 1.6), C31, 1.0, 0, 'music', .5); add(taiko_ens(1.4), C31, 1.1, 0, 'drums'); HITS.append(C31)
add(crowd(3.5, .1) * 2.0, C31 + .05, 1.0, 0, 'fx', .5); epic_drums(C31 + .3, Tw, 1.0, 2); hype_bass(C31 + .3, Tw, .6)
theme(C31 + .1, 'brass', 0, 0, 10, .85, beat=.24); theme(C31 + .1, 'strings', 12, 0, 10, .5, beat=.24)
for k, (dt, p) in enumerate(((.6, -.5), (.8, .5), (1.1, 0), (1.4, -.3), (1.7, .4))): add(firework(1 - k * .1), C31 + dt, .5, p, 'fx')
add(pop(), Bd + 3.7, .6, 0, 'fx'); add(ding(), Bd + 3.75, .5, 0, 'fx')
# 8 TWIST — PLAN Z: claps, warm choir, then the celebration
add(whoosh(.4), Tw - .05, .6, 0, 'fx'); add(squeak(.7, 50), Tw + .3, .6, 0, 'fx'); add(choir([62, 66, 69, 74], 1.8, .3, .6), Tw + .2, .5, 0, 'music', .5)
clap_loop(Tw + 1.0, Tw + 1.8, .7); add(whoosh(.5), Tw + 1.75, .8, 0, 'fx')
add(impact(1.6), Tw + 1.8, .9, 0, 'fx'); add(taiko_ens(1.2), Tw + 1.8, 1.0, 0, 'drums'); HITS.append(Tw + 1.8); add(crowd(1.7, .05) * 1.8, Tw + 1.8, .9, 0, 'fx', .5)
for at, ch in ((Tw + 1.85, [62, 66, 69]), (Tw + 2.15, [62, 66, 69, 74])): add(brass(ch, .5, .04), at, .85, 0, 'music', .4); add(taiko_ens(1.0), at, .7, 0, 'drums'); HITS.append(at)
epic_drums(Tw + 2.0, Cd, .8, 2); theme(Tw + 1.9, 'brass', 0, 0, 8, .7, beat=.26)
# 9 SCORECARD — marker on a soft bed, a ding on the circle
add(whoosh(.4), Cd - .05, .5, 0, 'fx'); add(squeak(.7, 60), Cd + .15, .6, 0, 'fx'); add(squeak(.5, 61), Cd + .9, .6, 0, 'fx'); add(squeak(.6, 62), Cd + 1.5, .6, 0, 'fx'); add(squeak(.5, 63), Cd + 2.2, .6, 0, 'fx')
theme(Cd + .1, 'strings', 12, 0, 6, .5, beat=.3); add(ding(), Cd + 2.7, .5, 0, 'fx'); clap_loop(Cd + 2.8, Cd + 3.4, .4)
# 10 END — the craft returns and beams him up
add(ufo_warble(1.2), En, .6, .2, 'fx'); add(beam_hum(2.6), En + .55, .7, 0, 'fx'); add(powerup(1.7), En + 1.3, .5, 0, 'fx'); add(whoosh(.5), En + 3.0, .7, 0, 'fx')
add(impact(1.6), En, .8, 0, 'fx'); add(taiko_ens(1.1), En, .9, 0, 'drums'); HITS.append(En); theme(En + .1, 'brass', 0, 12, 16, .7, beat=.3)
add(choir([62, 66, 69, 74], 3.0, .3, 1.0), En + .2, .45, 0, 'music', .5); epic_drums(En + .3, 29.6, .6, 1)
add(pop(), En + .9, .5, 0, 'fx'); add(ding(), En + .95, .35, 0, 'fx'); add(sting([62, 66, 69, 74]), En + 1.6, .7, 0, 'music', .4)


# ===== LIVE STADIUM CROWD: babble of many voices, a roar band, applause, whistles =====
_crng = np.random.default_rng(2015)
def bp(x, lo, hi): return lp(x, hi) - lp(x, lo)
def babble(d, voices=28):
    t = tv(d); out = np.zeros(len(t))
    for v in range(voices):
        f0 = 100 + _crng.random() * 160; vib = 1 + .04 * np.sin(2 * np.pi * (2 + _crng.random() * 4) * t + _crng.random() * 6)
        src = saw(f0, t * vib) * .5 + np.sin(2 * np.pi * f0 * 2 * t) * .2
        F = [(600, 1100), (350, 2300), (500, 1600), (300, 900), (700, 1300)][v % 5]
        sy = np.clip(np.sin(2 * np.pi * (2.5 + _crng.random() * 3) * t + _crng.random() * 6), 0, 1) ** .7    # syllables
        sy *= (np.sin(2 * np.pi * (.15 + _crng.random() * .3) * t + _crng.random() * 6) > -.3)                # phrases and pauses
        out += (bp(src, F[0] * .7, F[0] * 1.3) + .6 * bp(src, F[1] * .8, F[1] * 1.2)) * smooth(sy, .02 * SR)[:len(t)]
    return out / np.sqrt(voices) * .5
def applause(d, dens=180):
    n = int(d * SR); out = np.zeros(n); k = int(d * dens)
    at = _crng.integers(0, max(1, n - 3000), k); L = 1200; tt = np.arange(L) / SR
    for a in at:
        c = _crng.standard_normal(L) * np.exp(-tt * (250 + _crng.random() * 200)); out[a:a + L] += c * (.4 + .6 * _crng.random())
    return bp(out, 800, 6000) * .25
def whistle(d=.7):
    t = tv(d); f = 2400 + 500 * np.sin(np.pi * t / d) + 60 * np.sin(2 * np.pi * 9 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .05, .15) * .12
def stadium_bed(d, ex=.5):
    """ex 0 = murmur, 1 = full roar"""
    t = tv(d); roar = bp(noise(d), 250, 2600) * (.5 + .5 * np.sin(2 * np.pi * .23 * t) ** 2) * (.15 + .9 * ex)
    x = babble(d) * (.8 + .7 * ex) + roar + applause(d, 40 + 260 * ex) * (.3 + ex)
    for _ in range(int(d * (.6 + 2.5 * ex))):
        w = whistle(min(.4 + _crng.random() * .6, d * .8)); i = int(_crng.random() * max(1, len(x) - len(w))); m = min(len(w), len(x) - i); x[i:i + m] += w[:m] * (.5 + .5 * ex)
    return x * env(d, .25, .35)
def crowd_live(a, b, ex, gain=1.0, muffled=False):
    x = stadium_bed(b - a, ex)
    if muffled: x = lp(x, 700) * .55
    add(x, a, gain * .8, -.35, 'fx', .9); add(np.roll(x, int(.031 * SR)), a, gain * .8, .35, 'fx', .9)
def roar_swell(d=2.0):   # the "OHHH!" lift when a six goes up
    t = tv(d); sw = np.minimum(1, t / .18) * np.exp(-np.maximum(t - .5, 0) * 1.3)
    x = (babble(d, 36) * 2.2 + bp(noise(d), 300, 3000) * 1.1) * sw + applause(d, 420) * sw * 1.4
    return x
# 0-2 hook (in the stadium), room (muffled through the window), the field shots, the stands, ball 31, celebration, end
crowd_live(0, 2.05, .7, .9)
crowd_live(Rm, PA, .3, .8, True)
for P in (PA, PB, PC):
    crowd_live(P, P + .75, .3, .7, True); crowd_live(P + .7, P + 1.95, .6, 1.0); add(roar_swell(2.0), P + .7 + .78, 1.1, 0, 'fx', .9)
    crowd_live(P + 1.9, P + 2.6, .4, .75, True)
crowd_live(Fl, Fl + 1.6, .4, .7, True); crowd_live(Fl + 1.6, Bd, .9, 1.1)
crowd_live(Bd, Bd + 1.6, .25, .6, True); crowd_live(Bd + 1.6, Tw, .5, .9); add(roar_swell(3.0), Bd + 1.6 + .95, 1.4, 0, 'fx', .9)
crowd_live(Tw, Tw + 1.8, .5, .8, True); crowd_live(Tw + 1.8, Cd, 1.0, 1.1); add(roar_swell(2.0), Tw + 1.8, 1.0, 0, 'fx', .9)
crowd_live(Cd, En, .35, .6, True); crowd_live(En, 29.8, .6, .55)

# ============================ MIX ============================
t_all = np.arange(N) / SR
pump = np.ones(N)
for tk in HITS + KICKS:
    tk = W(tk)
    i = int(tk * SR); j = min(N, i + int(.35 * SR))
    if 0 <= i < N: pump[i:j] = np.minimum(pump[i:j], 1 - .5 * np.exp(-(t_all[i:j] - tk) / .12))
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
fi, fo = int(.02 * SR), int(.5 * SR)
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
