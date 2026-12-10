"""Score for episode 18 ("The One-Rupee Coin", Sachin): one continuous piece, 120 bpm, D minor / D major.
Playful pizzicato + coin clinks at Shivaji Park, gritty drums for Karachi 1989, a swirling orchestra for the Sharjah
storm, solo piano for 1999, choir + brass for 2011, soft strings for the farewell, a hopeful rise for the coin passing on.
Usage: python3 audio_sachin.py out.wav  (fully synthesized, stereo)"""
import sys, wave
import numpy as np

SR, DUR = 44100, 51.0
N = int(SR * DUR)
rng = np.random.default_rng(1818)
BUS = {k: np.zeros((N, 2)) for k in ('drums', 'music', 'pads', 'fx')}
HITS = []          # story times          # big drum hits: the pads duck under them
BEAT = .6          # 100 bpm
# pacing (same table as sachin.html): story seconds -> real seconds. Every add() takes STORY time.
_WR = [0, 3.0, 7.0, 8.4, 11.0, 13.2, 15.4, 17.6, 22.0, 24.4, 26.2, 29.0, 35.0, 39.0, 41.4, 47.4, 51.0]
_WS = [0, 2.5, 5.1, 5.9, 7.0, 8.3, 9.6, 11.0, 14.0, 15.4, 16.4, 18.0, 23.0, 25.6, 27.0, 31.0, 33.0]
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
Hk, Ne, Ka, St, W9, W1, By, Nw, En = 0, 2.5, 7.0, 11.0, 14.0, 18.0, 23.0, 27.0, 31.0
def coin_clink(g=1.0):
    t = tv(.9); s = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((3150, 1, 5), (4870, .6, 7), (6630, .4, 9), (8210, .25, 12)))
    return (s + hp(noise(.9), 5000) * np.exp(-t * 120) * .6) * .3 * g
def coin_spin(d=.5):
    t = tv(d); rate = 18 + 30 * t / d
    return hp(noise(d), 3000) * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(np.full(len(t), 1.0) * rate) / SR)) * env(d, .02, .1) * .35
def wind(d, g=1.0):
    t = tv(d); n = noise(d); return (lp(n, 500) * 1.2 + hp(lp(n, 3000), 800) * (.6 + .4 * np.sin(2 * np.pi * .7 * t))) * env(d, .4, .6) * g
def plane(d):
    t = tv(d); return lp(noise(d), 350) * (np.sin(np.pi * t / d) ** 2) * 1.3
def snore(d):
    t = tv(d); return lp(noise(d), 400) * np.maximum(0, np.sin(2 * np.pi * .8 * t)) ** 2 * .6
F9 = W9 + 1.4; C9 = W9 + 2.4; FLIP, CATCH = Nw + .6, Nw + 1.7
IK = [(0, .55), (Ne, .45), (Ne + 3.4, .2), (Ka - .1, .2), (Ka, .55), (Ka + .55, .8), (Ka + 1.3, .5), (Ka + 3.1, .85), (St, .6), (St + 1.2, 1.0),
      (W9 - .2, .7), (W9, .1), (C9, .35), (C9 + .5, .55), (W1, .85), (W1 + 2, 1.0), (By - .2, .75), (By, .25), (By + 2.6, .4), (By + 3.0, .7),
      (Nw, .45), (CATCH, .75), (En, .95), (33, .85)]
def I(t): return float(np.interp(t, [p for p, _ in IK], [v for _, v in IK]))
CH = [(0, D_), (.9, G_), (1.6, A7), (Ne, D_), (Ne + .9, G_), (Ne + 1.8, A7), (Ne + 2.6, D_), (Ne + 3.4, G_), (Ne + 4.0, D_),
      (Ka, Dm), (Ka + 1.3, Bb), (Ka + 2.0, A_), (Ka + 2.6, Dm), (Ka + 3.3, Bb),
      (St, Dm), (St + .6, Gm), (St + 1.2, Bb), (St + 1.9, C_), (St + 2.5, A_),
      (W9, Dm), (W9 + 1.4, Bb), (C9, F_), (C9 + .8, C_), (C9 + 1.3, Dm),
      (W1, D_), (W1 + 1.0, Bm), (W1 + 2.0, G_), (W1 + 3.0, A7), (W1 + 4.0, D_),
      (By, Bb), (By + 1.3, F_), (By + 2.0, Gm), (By + 2.6, D_), (By + 3.3, G_),
      (Nw, D_), (Nw + 1.0, Bm), (Nw + 1.7, G_), (Nw + 2.6, A7), (En, D_), (En + 1.0, G_), (En + 1.5, D_)]
for k, (at, ch) in enumerate(CH):
    nxt = CH[k + 1][0] if k + 1 < len(CH) else 33.4
    d = W(nxt) - W(at)
    pad(ch[:3], at, d + .8, .3 + .6 * I(at), 1200 + 3600 * I(at))
    if not (W9 <= at < C9): lowend(ch, at, d + .04, .3 + .6 * I(at))
    if I(at) > .75: add(choir([n + 12 for n in ch[:3]], d + .5, .3, .5), at, .15 + .5 * (I(at) - .6), 0, 'music', .5)
def chord_at(t):
    c = CH[0][1]
    for at, ch in CH:
        if at <= t + 1e-6: c = ch
    return c
def comic(a, b, vol=1.0):
    r0, tt, b = W(a), W(a), W(b)
    while tt < b - 1e-6:
        st = Wi(tt); ch, k = chord_at(st), int(round((tt - r0) / (BEAT / 2)))
        notes = ch + [ch[0] + 12]
        add(pizz(notes[[0, 2, 1, 3, 2, 1, 3, 2][k % 8] % len(notes)] + 12, .45, .8 + .2 * (k % 2 == 0)), st, .55 * vol, (-1) ** k * .35, 'music')
        if k % 2 == 0: add(bassoon(ROOTS[id(ch)] + 12 + (7 if k % 4 == 2 else 0), .2), st, .5 * vol, -.1, 'music')
        tt += BEAT / 2
comic(0, Ne + 3.3, 1.0)
rt = 0.0
while rt < W(32.4):
    tt = Wi(rt); ch, k = chord_at(tt), int(round(rt / (BEAT / 2)))
    if (Ka + 1.3 < tt < W9 - .1) or (W1 < tt < By - .1) or (CATCH < tt < 32.4):
        m = (ch[:3] + [ch[0] + 12])[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + 12
        add(spicc([m], .26), tt, .15 + .5 * I(tt), (-1) ** k * .25, 'music')
    rt += BEAT / 2
epic_drums(Ka + 1.3, St, .7, 1); epic_drums(St, W9 - .1, .95, 2); epic_drums(W1, By - .1, .9, 2); epic_drums(CATCH, En, .65, 1); epic_drums(En, 32.6, .7, 1)
# the theme, passed hand to hand
theme(Ne + 3.4, 'flute', 12, 0, 4, .4, beat=.3)
theme(Ka + 1.3, 'cello', -24, 0, 4, .7, beat=.35)
theme(St + 1.2, 'brass', 0, 8, 16, .8, beat=.22); theme(St + 1.2, 'strings', 12, 8, 16, .45, beat=.22)
theme(W9 + .2, 'piano', -12, 0, 8, .75, beat=.42)
theme(C9 + .3, 'strings', 0, 8, 12, .6, beat=.35)
theme(W1 + .2, 'brass', 0, 0, 16, .85, beat=.3); theme(W1 + .2, 'strings', 12, 0, 16, .5, beat=.3)
theme(By + .1, 'strings', 0, 0, 8, .55, beat=.33); theme(By + .3, 'cello', -24, 0, 6, .6, beat=.4)
theme(Nw + .2, 'piano', -12, 0, 4, .6, beat=.35); theme(CATCH, 'brass', 0, 8, 16, .85, beat=.33); theme(CATCH, 'strings', 12, 8, 16, .5, beat=.33)
theme(En, 'brass', 0, 12, 16, .9, beat=.4)

# ---- SFX ----
add(coin_clink(1.2), .1, .9, .2, 'fx'); add(chime3(), .15, .3, .3, 'fx'); add(riser(1.0, .8), .2, .35, 0, 'fx')
add(brass([62, 66, 69], .3, .03), .7, .7, 0, 'music', .4); add(taiko_ens(1.0), .7, .8, 0, 'drums'); HITS.append(.7)
add(brass([62, 67, 71], .4, .03), 1.25, .8, 0, 'music', .4); add(taiko_ens(1.1), 1.25, .9, 0, 'drums'); HITS.append(1.25)
add(coin_clink(), 1.3, .7, -.2, 'fx')
for at in (Ne, Ka, St, W9, W1, By, Nw, En): add(coin_spin(.5), at - .25, .7, 0, 'fx'); add(whoosh(.5), at - .25, .35, 0, 'fx')
for c in (Ne + .55, Ne + 1.3 + .55): add(bat_crack(), c, .9, 0, 'fx'); add(coin_clink(), c + .1, .6, .4, 'fx'); add(boing(.4), c + .3, .35, -.3, 'fx')
add(wahwah(), Ne + 2.0, .5, 0, 'music'); add(wahwah(), Ne + 2.7, .5, 0, 'music')
for k in range(11): add(coin_clink(.6 + .04 * k), Ne + 2.6 + k * .065, .45, (-1) ** k * .3, 'fx')
add(snore(2.6), Ne + 3.5, .4, -.3, 'fx'); add(celesta(86, 1.2), Ne + 3.5, .35, .3, 'music'); add(celesta(90, 1.2), Ne + 3.9, .3, .3, 'music')
# Karachi
HIT1 = Ka + .55
add(whoosh(.4), HIT1 - .35, .6, .4, 'fx'); add(punch(), HIT1, 1.0, 0, 'fx'); add(impact(1.6), HIT1, .9, 0, 'fx'); add(boom(1.6), HIT1, .5, 0, 'fx'); HITS.append(HIT1)
add(heartbeat(.8), HIT1 + .4, .5, 0, 'drums')
add(taiko_ens(1.2), Ka + 1.65, 1.0, 0, 'drums'); add(braam(38, 1.2), Ka + 1.65, .7, 0, 'music', .5); HITS.append(Ka + 1.65)
add(crowd(7, .3), Ka, .2, 0, 'fx', .5)
HIT2 = Ka + 2.6 + .5
add(bat_crack(), HIT2, 1.2, 0, 'fx'); add(impact(1.6), HIT2, .8, 0, 'fx'); add(crash(2.0), HIT2, .5, 0, 'drums'); HITS.append(HIT2); add(crowd(1.5, .05) * 1.5, HIT2 + .05, .8, 0, 'fx', .5)
# Sharjah
add(wind(4.6, 1.0), St, .6, 0, 'fx'); add(rumble(1.4), St, .5, 0, 'fx')
HIT3 = St + 1.2
add(riser(.7, .9), HIT3 - .7, .5, 0, 'fx'); add(bat_crack(), HIT3, 1.3, 0, 'fx'); add(impact(2.0), HIT3, 1.0, 0, 'fx'); add(crash(2.4), HIT3, .6, 0, 'drums'); HITS.append(HIT3)
add(crowd(1.8, .05) * 1.6, HIT3 + .05, .95, 0, 'fx', .5); add(braam(50, 1.4), HIT3 + .25, .8, 0, 'music', .5)
add(taiko_ens(1.1), St + 1.45, .9, 0, 'drums'); add(taiko_ens(1.2), St + 1.7, 1.0, 0, 'drums'); HITS += [St + 1.45, St + 1.7]
# 1999
add(rain(2.4), W9, .35, 0, 'fx'); add(phone_ring(.7), W9 + .02, .5, .3, 'fx')
add(plane(1.8), F9 - .05, .5, 0, 'fx')
add(riser(.6, .7), C9 - .6, .3, 0, 'fx'); add(choir([62, 65, 69, 74], 1.6, .4, .9), C9 + .4, .6, 0, 'music', .5)
add(impact(1.2), C9 + .3, .6, 0, 'fx'); add(crowd(1.4, .2), C9 + .3, .4, 0, 'fx', .5)
# 2011
for k, (dt, p) in enumerate(((0, -.5), (.3, .5), (.7, 0), (1.4, -.3), (2.0, .4))): add(firework(1 - k * .1), W1 + dt, .5, p, 'fx')
add(crowd(6.5, .2) * 1.3, W1, .7, 0, 'fx', .5); add(impact(1.8), W1, .8, 0, 'fx'); add(crash(2.4), W1, .5, 0, 'drums'); HITS.append(W1)
add(braam(50, 1.4), W1 + .8, .7, 0, 'music', .5); add(taiko_ens(1.2), W1 + .8, .9, 0, 'drums'); HITS.append(W1 + .8)
add(choir([62, 66, 69, 74], 2.6, .3, 1.0), W1 + 1.6, .55, 0, 'music', .5)
# farewell
add(crowd(4.0, .6), By, .15, 0, 'fx', .5); add(footsteps(2.0, 3.0), By, .35, 0, 'fx'); add(thud(), By + 1.35, .4, 0, 'fx')
add(piano(74, 2.0, .7), By + 1.4, .45, 0, 'music')
add(reverse_swell(.5), By + 2.1, .5, 0, 'fx'); add(coin_clink(1.3), By + 2.6, .9, 0, 'fx'); add(impact(1.4), By + 2.6, .7, 0, 'fx')
add(brass([62, 66, 69, 74], 1.0, .04), By + 2.65, .75, 0, 'music', .5); add(taiko_ens(1.1), By + 2.65, .85, 0, 'drums'); HITS.append(By + 2.65)
add(taiko_ens(1.0), By + 3.4, .8, 0, 'drums'); HITS.append(By + 3.4)
# the coin passes on
add(coin_clink(1.1), FLIP, .8, -.3, 'fx'); add(coin_spin(1.0), FLIP + .05, .6, 0, 'fx'); add(coin_clink(.9), CATCH, .8, .3, 'fx'); add(slap(), CATCH, .5, .3, 'fx')
add(impact(1.2), CATCH + .25, .6, 0, 'fx'); add(taiko_ens(1.0), CATCH + .25, .8, 0, 'drums'); HITS.append(CATCH + .25)
# end card
add(riser(.6, .8), En - .6, .4, 0, 'fx'); add(coin_spin(.7), En, .7, 0, 'fx'); add(coin_clink(1.3), En + .7, .9, 0, 'fx')
for at, ch in ((En, [62, 66, 69]), (En + .2, [59, 62, 66]), (En + .45, [62, 66, 69])): add(brass(ch, .5, .04), at, .75, 0, 'music', .4); add(taiko_ens(1.0), at, .85, 0, 'drums'); HITS.append(at)
add(pop(), En + .5, .5, 0, 'fx'); add(pop(), En + 1.0, .5, 0, 'fx'); add(ding(), En + 1.0, .35, 0, 'fx')
add(choir([62, 66, 69, 74], 2.0, .2, 1.0), En + 1.5, .55, 0, 'music', .5)

# ---- anime cut: hype layer + stings ----
def powerup(d=.9):   # rising charge + flame burst for an aura
    t = tv(d); sw = np.sin(2 * np.pi * np.cumsum(200 + 1400 * (t / d) ** 2) / SR) * .35 * (t / d)
    return sw + lp(noise(d), 1500) * (t / d) ** 3 * 1.2
def sting(ch, g=1.0): return brass(ch, .28, .02) * g
def hype_bass(a, b, vol=.5):   # eighth-note driving bass in real time
    rt, r1, k = W(a), W(b), 0
    while rt < r1 - 1e-6:
        st = Wi(rt); m = ROOTS[id(chord_at(st))] + (12 if k % 2 else 0); tt = tv(.24)
        x = np.tanh(2.5 * (saw(mtof(m), tt) * .6 + np.sin(2 * np.pi * mtof(m) * tt))) * env(.24, .005, .08) * .35
        add(lp(x, 1400), st, vol, 0, 'music'); rt += BEAT / 2; k += 1
epic_drums(Ne, Ne + 2.6, .55, 1)
hype_bass(Ne, Ne + 2.6, .45); hype_bass(Ka + 1.75, St, .5); hype_bass(St + 1.2, W9 - .1, .55); hype_bass(Nw + 1.85, En, .5)
add(ding(), .45, .5, 0, 'fx'); add(coin_clink(1.2), .5, .6, .3, 'fx'); add(sting([62, 66, 69, 74]), .55, .8, 0, 'music', .4); add(punch(), .55, .6, 0, 'fx')   # money eyes / MINE.
for c, ch in ((Ne + .55, [62, 66, 69]), (Ne + 1.85, [64, 67, 71])): add(sting(ch), c, .75, 0, 'music', .4); add(whoosh(.5), c + .05, .5, .4, 'fx')
for k in range(3): add(coin_clink(1.0), Ne + 2.95 + k * .05, .7, .2, 'fx')
add(ui_bell(96), Ne + 2.95, .4, 0, 'fx')          # KA-CHING
add(boing(.5), Ne + 2.65, .35, .4, 'fx')           # waterfall tears
add(sting([62, 65, 69]), Ka + .55, .8, 0, 'music', .4)   # WHAM
add(powerup(.9), Ka + 1.3 + .05, .8, 0, 'fx'); add(fire_whoosh(1.2), Ka + 1.3 + .32, .8, 0, 'fx'); add(sting([62, 65, 69, 74], 1.1), Ka + 1.3 + .45, .9, 0, 'music', .4)
add(fire_whoosh(1.0), Ka + 2.6 + .5, .7, 0, 'fx'); add(sting([62, 66, 69, 74]), Ka + 2.6 + .85, .9, 0, 'music', .4)   # BOOM / FOUR!
for k in range(4): add(lp(noise(.18), 1200) * env(.18, .005, .08) * .8, St + .2 + k * .35, .4, (-1) ** k * .5, 'fx')   # coughs
add(fire_whoosh(1.6), St + 1.2, .8, 0, 'fx'); add(sting([62, 65, 70, 74], 1.1), St + 1.5, .9, 0, 'music', .4); add(sting([65, 69, 72, 77], 1.1), St + 1.8, .9, 0, 'music', .4)
add(celesta(93, 1.6), W9 + 2.4 + .8, .45, .2, 'music'); add(celesta(98, 1.6), W9 + 2.4 + .95, .35, .2, 'music')   # the star twinkles
add(boing(.35), W1 + 1.8, .35, -.4, 'fx'); add(boing(.35), W1 + 2.2, .3, -.4, 'fx')   # wobbly legs
add(powerup(.7), Nw + 1.7 + .05, .8, .3, 'fx'); add(fire_whoosh(1.2), Nw + 1.7 + .2, .7, .3, 'fx'); add(sting([62, 66, 69, 74], 1.1), Nw + 1.7 + .05, .85, 0, 'music', .4)

# ============================ MIX ============================
t_all = np.arange(N) / SR
pump = np.ones(N)
for tk in HITS:
    tk = W(tk)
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
