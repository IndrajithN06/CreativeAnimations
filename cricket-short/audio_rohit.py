"""Score for episode 17 ("Rohit Forgets Everything... Except This"): one continuous piece, 120 bpm.
Bouncy pizzicato for the forgetfulness gags, silence at the turn, piano + cello for Ahmedabad 2023, brass and
taikos for the two trophies, a lone cello for the captaincy, hype drums for "just a batter", a full rise for 2027.
Usage: python3 audio_rohit.py out.wav  (fully synthesized, stereo)"""
import sys, wave
import numpy as np

SR, DUR = 44100, 33.0
N = int(SR * DUR)
rng = np.random.default_rng(1717)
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

Hk, Ga, Tu, Wc, Wi, Ca, Gy, Nw, En = 0, 2.5, 8.0, 10.0, 12.5, 17.0, 21.0, 27.0, 31.0
GB, GC = Ga + 1.85, Ga + 3.65
CUP1, CUP2 = Wi + 1.7, Wi + 3.1
HIT, ROAR = Gy + 1.8 + .6, Gy + 4.15
D_, G_, A7, Bm = [50, 54, 57], [43, 47, 50], [45, 49, 52, 55], [47, 50, 54]
ROOTS.update({id(D_): 38, id(G_): 31, id(A7): 33, id(Bm): 35})
IK = [(0, .5), (Ga, .45), (GC + .9, .3), (Tu, .05), (Wc, .25), (Wi - .3, .4), (CUP1, .95), (Ca - .2, .8), (Ca + .3, .12), (Gy, .4), (HIT, .95), (ROAR, 1.0),
      (Nw, .7), (Nw + .5, .85), (En, .95), (33, .85)]
def I(t): return float(np.interp(t, [p for p, _ in IK], [v for _, v in IK]))
CH = [(0, D_), (.85, G_), (1.6, A7), (Ga, D_), (Ga + .9, G_), (GB, D_), (GB + .9, A7), (GC, Bm), (GC + .9, A7),
      (Tu, Dm), (Wc, Dm), (Wc + 1.2, Bb), (Wi - .5, A_), (Wi, D_), (Wi + .85, G_), (CUP1, D_), (CUP1 + .7, A7), (CUP2, D_), (CUP2 + .7, G_), (CUP2 + 1.2, DM),
      (Ca, Dm), (Ca + 1.5, Bb), (Ca + 2.8, Gm), (Ca + 3.5, A_), (Gy, Dm), (Gy + .9, Bb), (HIT, F_), (HIT + .6, C_), (ROAR, Dm), (ROAR + .9, Bb),
      (Nw, Dm), (Nw + .3, Bb), (Nw + 1.2, F_), (Nw + 2.2, C_), (Nw + 3.2, A_), (En, DM), (En + 1.0, G_), (En + 1.5, DM)]
for k, (at, ch) in enumerate(CH):
    nxt = CH[k + 1][0] if k + 1 < len(CH) else 33.4
    d = nxt - at
    if Tu <= at < Wc: continue                     # the turn: nothing but a drone and one piano note
    pad(ch[:3], at, d + .8, .35 + .6 * I(at), 1300 + 3400 * I(at))
    lowend(ch, at, d + .04, .35 + .6 * I(at))
    if I(at) > .7: add(choir([n + 12 for n in ch[:3]], d + .5, .3, .5), at, .15 + .5 * (I(at) - .6), 0, 'music', .5)
def chord_at(t):
    c = CH[0][1]
    for at, ch in CH:
        if at <= t + 1e-6: c = ch
    return c
def comic(a, b, vol=1.0):
    tt = a
    while tt < b - 1e-6:
        ch, k = chord_at(tt), int(round((tt - a) / (BEAT / 2)))
        notes = ch + [ch[0] + 12]
        add(pizz(notes[[0, 2, 1, 3, 2, 1, 3, 2][k % 8] % len(notes)] + 12, .45, .8 + .2 * (k % 2 == 0)), tt, .55 * vol, (-1) ** k * .35, 'music')
        if k % 2 == 0: add(bassoon(ROOTS[id(ch)] + 12 + (7 if k % 4 == 2 else 0), .2), tt, .5 * vol, -.1, 'music')
        tt += BEAT / 2
comic(0, GC + .6, 1.0)
tt = 0.0
while tt < 32.4:
    ch, k = chord_at(tt), int(round(tt / (BEAT / 2)))
    if (Wi < tt < Ca - .2) or (Gy < tt < 32.4):
        m = (ch[:3] + [ch[0] + 12])[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + 12
        add(spicc([m], .22), tt, .15 + .5 * I(tt), (-1) ** k * .25, 'music')
    tt += BEAT / 2
epic_drums(CUP1, CUP2 + 1.4, .75, 2)
epic_drums(Gy, Nw, .9, 2); epic_drums(Nw + .3, En, .7, 1); epic_drums(En, 32.6, .7, 1)
# the theme, passed hand to hand
theme(Tu + 1.0, 'piano', -12, 0, 3, .6, beat=.7)
theme(Wc, 'piano', -12, 0, 6, .7, beat=.55); theme(Wc + .6, 'cello', -24, 0, 6, .6, beat=.55)
theme(Wi + .1, 'flute', 12, 0, 8, .45, beat=.25)
theme(CUP1, 'brass', 0, 8, 16, .85, beat=.3); theme(CUP1, 'strings', 12, 8, 16, .5, beat=.3)
theme(Ca + .3, 'cello', -24, 0, 7, .8, beat=.6)
theme(Gy + .2, 'brass', -12, 0, 8, .6, beat=.25)
theme(Nw + .3, 'brass', 0, 8, 16, .9, beat=.38); theme(Nw + .3, 'strings', 12, 8, 16, .55, beat=.38)
theme(En, 'brass', 0, 12, 16, .9, beat=.4)

# ---- SFX ----
for at in (.15, .35, .55, .75, .95): add(slap(), at, .9, (-1) ** int(at * 10) * .4, 'fx')
add(brass([62, 66, 69], .3, .03), .45, .7, 0, 'music', .4); add(taiko_ens(1.0), .45, .8, 0, 'drums'); HITS.append(.45)
add(brass([62, 67, 71], .3, .03), .85, .75, 0, 'music', .4); add(taiko_ens(1.0), .85, .8, 0, 'drums'); HITS.append(.85)
add(boing(.4), 1.0, .5, .4, 'fx'); add(boing(.4), 1.15, .4, -.4, 'fx')
add(engine(1.6), Ga, .5, .3, 'fx'); add(bus_horn(.45), Ga + .15, .6, .4, 'fx'); add(whoosh(.5), Ga + .4, .6, .5, 'fx')
add(ding(), Ga + .95, .4, -.3, 'fx'); add(wahwah(), Ga + 1.0, .55, 0, 'music')
add(ringtone(1.6), GB + .05, .55, .3, 'fx'); add(boing(.4), GB + .25, .35, -.3, 'fx'); add(punch(), GB + 1.05, .6, 0, 'fx'); add(wahwah(), GB + 1.05, .5, 0, 'music')
add(ping(), GC + .05, .7, .2, 'fx'); add(clink(), GC + .95, .6, .2, 'fx'); add(crickets(2.0), GC + .5, .9, 0, 'fx'); add(wahwah(), GC + 1.0, .5, 0, 'music')
# the turn: silence, one note
add(boom(2.0), Tu, .5, 0, 'fx'); add(heartbeat(.8), Tu + .3, .55, 0, 'drums'); add(heartbeat(.8), Tu + 1.2, .5, 0, 'drums')
t_ = tv(2.2); add(np.sin(2 * np.pi * mtof(38) * t_) * env(2.2, .4, .6) * .25, Tu, 1.0, 0, 'music')
add(slap(), Tu + .6, .5, 0, 'fx'); add(piano(62, 2.5, .8), Tu + .65, .6, 0, 'music')
add(crowd(2.5, .5), Wc, .12, 0, 'fx', .5)
# two trophies
add(riser(1.0, .9), Wi - 1.0, .5, 0, 'fx'); add(crowd(4.5, .3), Wi, .35, 0, 'fx', .5)
add(boing(.35), Wi + .85, .45, .3, 'fx'); add(crunch_ := hp(noise(.2), 2000) * np.exp(-tv(.2) * 30), Wi + .9, .6, .2, 'fx')
for at in (CUP1, CUP2):
    add(impact(1.8), at, .9, 0, 'fx'); add(crash(2.4), at, .55, 0, 'drums'); add(brass([62, 66, 69, 74], 1.0, .04), at, .85, 0, 'music', .5); HITS.append(at)
    add(crowd(1.5, .05) * 1.6, at + .05, .9, 0, 'fx', .5)
for k, (dt, p) in enumerate(((.1, -.5), (.4, .5), (.7, 0), (1.1, -.3))): add(firework(1 - k * .1), CUP2 + dt, .5, p, 'fx')
add(taiko_ens(1.2), CUP2 + .3, .9, 0, 'drums'); add(braam(50, 1.4), CUP2 + .3, .6, 0, 'music', .5)
# the captaincy
add(peel(), Ca + 1.6, .8, -.3, 'fx'); add(whoosh(.5), Ca + 1.9, .4, -.5, 'fx'); add(heartbeat(.8), Ca + 2.8, .5, 0, 'drums')
# just a batter
add(fire_whoosh(1.4), Gy, .8, 0, 'fx'); add(impact(1.2), Gy, .6, 0, 'fx')
add(punch(), Gy + .25, .8, -.3, 'fx'); add(punch(), Gy + .8, .8, .3, 'fx')
add(riser(.5, .8), HIT - .5, .5, 0, 'fx'); add(thud(), HIT - .24, .5, .3, 'fx'); add(bat_crack(), HIT, 1.2, 0, 'fx'); add(impact(2.0), HIT, .9, 0, 'fx'); add(crash(2.0), HIT, .5, 0, 'drums'); HITS.append(HIT)
add(crowd(2.0, .05) * 1.6, HIT + .05, .95, 0, 'fx', .5); add(brass([65, 69, 72], .6, .03), HIT + .2, .8, 0, 'music', .4)
add(impact(2.0), ROAR, 1.0, 0, 'fx'); add(braam(50, 1.6), ROAR, .9, 0, 'music', .5); add(taiko_ens(1.2), ROAR, 1.0, 0, 'drums'); HITS.append(ROAR)
add(crowd(1.4, .05) * 1.5, ROAR + .05, .9, 0, 'fx', .5); add(fire_whoosh(1.2), ROAR, .6, 0, 'fx')
add(taiko_ens(1.1), Gy + 4.55, .9, 0, 'drums'); HITS.append(Gy + 4.55)
# the last note
add(slap(), Nw + .3, 1.2, 0, 'fx'); add(impact(1.4), Nw + .3, .7, 0, 'fx'); add(taiko_ens(1.1), Nw + .3, .9, 0, 'drums'); HITS.append(Nw + .3)
add(ding(), Nw + .6, .4, .3, 'fx'); add(slap(), Nw + 1.2, .8, .2, 'fx'); add(choir([62, 65, 69, 74], 2.0, .3, .9), Nw + 2.2, .5, 0, 'music', .5)
# end card
add(riser(.6, .8), En - .6, .4, 0, 'fx')
for at, ch in ((En, [62, 65, 69]), (En + .2, [58, 62, 65]), (En + .4, [62, 66, 69])): add(brass(ch, .5, .04), at, .75, 0, 'music', .4); add(taiko_ens(1.0), at, .85, 0, 'drums'); HITS.append(at)
add(pop(), En + .45, .5, 0, 'fx'); add(pop(), En + .95, .5, 0, 'fx'); add(ding(), En + 1.0, .35, 0, 'fx')
add(choir([62, 66, 69, 74], 2.0, .2, 1.0), En + 1.5, .55, 0, 'music', .5)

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
