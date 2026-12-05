"""Score for episode 13 ("Whites. A Memory."): an original cinematic trailer score in D minor, 120 bpm.
One piano motif carries the whole film: soft in the memories, roaring in the aggressive chapters,
broken and slow in the pain, sung by a cello in the goodbye, and blasted by the full orchestra at the end.
Usage: python3 audio_whites.py out.wav  (fully synthesized, stereo)"""
import sys, wave
import numpy as np

SR, DUR = 44100, 28.0
N = int(SR * DUR)
rng = np.random.default_rng(1818)
T = dict(hook=0, adel=2.0, grind=5.0, army=8.0, drive=11.0, aus=14.0, era=17.0, pain=20.0, bye=23.0, end=26.0)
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


# ============================ harmony ============================
Dm, Bb, F_, C_, Gm, A_ = [50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55], [43, 46, 50], [45, 49, 52]
BASS = {id(Dm): 38, id(Bb): 34, id(F_): 41, id(C_): 36, id(Gm): 31, id(A_): 33}
def bass_of(ch): return BASS[id(ch)]
PROG = [Dm, Bb, F_, C_]
# the motif (beat, midi, beats) over one 4-bar cycle of PROG (8 beats? no: 4 beats per bar, 16 beats)
MOTIF = [(0, 69, 1), (1, 74, 1), (2, 77, 1.5), (3.5, 76, .5),
         (4, 74, 1.5), (5.5, 72, .5), (6, 74, 1), (7, 77, 1),
         (8, 77, 1.5), (9.5, 76, .5), (10, 77, 1), (11, 81, 1),
         (12, 79, 2), (14, 76, 1), (15, 72, 1)]
def motif(start, inst, transpose=0, vel=1.0, beat=BEAT, upto=16, pan=0.0, bus='music', gain=1.0, frm=0):
    for b, m, l in MOTIF:
        if b >= upto: break
        if b < frm: continue
        d = l * beat
        if inst == 'piano': add(piano(m + transpose, d + 1.6, vel), start + b * beat, gain, pan, bus)
        elif inst == 'brass': add(brass([m + transpose, m + transpose - 12], d * 1.05, .08), start + b * beat, gain, pan, bus, .4)
        elif inst == 'strings': add(ens([m + transpose], d * 1.1 + .2, 4200, .06, .25, seed=b), start + b * beat, gain, pan, bus, .5)
        elif inst == 'cello': add(cello(m + transpose, d * 1.05 + .1), start + b * beat, gain, pan, bus, .4)
        elif inst == 'choir': add(choir([m + transpose], d + .3, .08, .3), start + b * beat, gain, pan, bus, .4)
def ostinato(start, end, chords, vol=1.0, sixteenth=True, bright=3800, origin=None):
    """spiccato strings: 16ths around the chord, accents on the beat"""
    step = BEAT / (4 if sixteenth else 2); k = 0; tt = start
    pat = [0, 2, 1, 2]
    while tt < end - 1e-6:
        bar = int((tt - (start if origin is None else origin)) // (BEAT * 4)); ch = chords[bar % len(chords)]
        n = ch[pat[k % 4]] - 12 + (12 if k % 8 >= 6 else 0)
        acc = 1.0 if k % 4 == 0 else .6
        add(spicc([n], .2, bright), tt, vol * acc, (-.35 if k % 2 else .35), 'music')
        k += 1; tt += step
def epic_drums(start, end, vol=1.0, dense=1):
    """trailer pattern per bar: TAIKO . . taiko | . TAIKO . (toms) with a snare backbeat when dense>=2"""
    tt = start; bar = 0
    while tt < end - 1e-6:
        for b, kind in ((0, 'T'), (1.5, 't'), (2, 'T'), (3, 's'), (3.5, 'tt')):
            at = tt + b * BEAT
            if at >= end: break
            if kind == 'T': add(taiko_ens(1.0), at, vol, 0, 'drums'); HITS.append(at)
            elif kind == 't': add(taiko(.6, 60), at, vol, -.3, 'drums')
            elif kind == 's' and dense >= 2: add(snare(1.0), at, vol * .7, .1, 'drums')
            elif kind == 'tt' and dense >= 2:
                add(tom(45, .7), at, vol, .4, 'drums'); add(tom(41, .8), at + BEAT / 4, vol, -.4, 'drums')
        tt += BEAT * 4; bar += 1
def pad(ch, at, d, vol=1.0, cutoff=2600, oct_up=True):
    notes = ch + ([ch[0] + 12] if oct_up else [])
    add(ens(notes, d, cutoff, .5, .9, seed=int(at * 10)), at, vol, -.25, 'pads', .6)
    add(ens(notes, d, cutoff, .5, .9, seed=int(at * 10) + 7), at, vol, .25, 'pads', .6)
def lowend(ch, at, d, vol=1.0):
    t = tv(d); m = bass_of(ch)
    add((np.sin(2 * np.pi * mtof(m) * t) + .2 * np.tanh(3 * np.sin(2 * np.pi * mtof(m) * 2 * t))) * env(d, .02, .2) * .45, at, vol, 0, 'music')


# ============================ SCORE ============================
# ---- 0: HOOK: heartbeat, a jersey falls, then the BRAAM ----
add(heartbeat(1.0), .0, 1.0, 0, 'drums'); add(heartbeat(.8), .42, .9, 0, 'drums')
add(piano(74, 3.0, .9), .05, .7, 0, 'music'); add(piano(62, 3.0, .7), .05, .5, 0, 'music')
add(whoosh(.7), .05, .5, .2, 'fx')
add(reverse_swell(.75), .05, .55, 0, 'fx')
H = .8
add(braam(50, 2.4), H, 1.0, 0, 'music', .5); add(impact(2.4), H, 1.0, 0, 'fx'); add(taiko_ens(1.2), H, 1.0, 0, 'drums'); HITS.append(H)
add(crash(3.0), H, .6, 0, 'drums'); add(stump_hit(), H + .02, .8, .4, 'fx'); add(boom(), H, .8, 0, 'fx')
add(choir([38 + 12, 45 + 12, 50 + 12], 1.4, .05, .5), H, .8, 0, 'music', .5)
add(ens([38, 50], 1.4, 1500, .05, .4), H, .8, 0, 'pads', .6)
for k in range(6): add(taiko(.35 + k * .1, 58), 1.25 + k * .12, .7, (-1) ** k * .3, 'drums')
add(riser(1.0, .9), 1.0, .6, 0, 'fx')

# ---- 2-11: the memories: motif on piano, then the orchestra joins chapter by chapter ----
add(projector(21.0), T['adel'], .22, 0, 'fx')
A = T['adel']
for i, ch in enumerate(PROG):                                   # 2.0 - 10.0: one full cycle (4 bars x 2 s)
    pad(ch, A + i * 2, 2.3, .55 + .1 * i, 1800 + 500 * i)
    lowend(ch, A + i * 2, 2.0, .7 + .1 * i)
motif(A, 'piano', 0, .95, pan=-.1)
for k in range(8): add(harp(Dm[k % 3] + 24 - 12 * (k > 3)), A + k * .125, .4, .3, 'music')
# Adelaide: 115 and 141 slams
add(whoosh(.4), A + .85, .5, 0, 'fx'); add(taiko_ens(.8), A + 1.0, .9, 0, 'drums'); HITS.append(A + 1.0)
for at, ch in ((A + 1.15, [62, 69, 74]), (A + 1.75, [65, 69, 77])):
    add(brass(ch, .5, .05), at, .9, 0, 'music', .4); add(taiko_ens(1.0), at, 1.0, 0, 'drums'); HITS.append(at); add(crash(1.6), at, .3, 0, 'drums')
add(crowd(2.6), A + 1.1, .55, 0, 'fx', .5)
# the grind: spiccato ostinato starts, pulse on the beat
G = T['grind']
ostinato(G, T['drive'], PROG, .8, origin=T['adel'])
for k in range(int((T['army'] - G) / BEAT)): add(taiko(.4, 46), G + k * BEAT, .8, 0, 'drums')
add(whoosh(.5), G + 1.25, .5, 0, 'fx')
for k, (at, m) in enumerate(((G + 1.4, 62), (G + 1.8, 65), (G + 2.2, 69))):
    add(brass([m, m + 7, m + 12], .45, .04), at, .8 + .1 * k, 0, 'music', .4); add(taiko_ens(.9 + .1 * k), at, 1.0, 0, 'drums'); HITS.append(at)
add(riser(.6, .7), G + 2.4, .5, 0, 'fx')
# the pace army: full trailer drums, low brass ostinato, the motif on strings
R = T['army']
epic_drums(R, T['drive'] - .4, 1.0, 2)
motif(A, 'strings', 0, frm=12, gain=.8)                          # strings take the motif's last bar with the piano
motif(A, 'brass', -12, frm=12, gain=.5)
for k in range(6): add(brass([38 if k % 2 == 0 else 41, 50 if k % 2 == 0 else 53], .45, .05, 900), R + k * BEAT, .55, 0, 'music')
for k in range(3): add(taiko(.5, 44), R + .3 + k * .5, .6, (-1) ** k * .5, 'drums')       # the quicks walking in
add(whoosh(.3), R + 1.6, .7, .5, 'fx'); add(stump_hit(), R + 1.85, 1.0, 0, 'fx'); add(impact(2.0), R + 1.85, .9, 0, 'fx'); add(crash(), R + 1.85, .6, 0, 'drums'); HITS.append(R + 1.85)
add(braam(53, 1.4), R + 2.0, .8, 0, 'music', .5)
add(roll(.6, .9), R + 2.4, 1.0, 0, 'drums'); add(riser(.9, 1.0), R + 2.1, .7, 0, 'fx')

# ---- 11: the drive: slow motion, the world goes quiet, then CRACK ----
Dv = T['drive']
add(boom(), Dv, .7, 0, 'fx')
add(choir([62, 65, 69], 1.6, .3, .5), Dv, .7, 0, 'music', .5)
add(ens([38, 50, 57], 1.6, 900, .2, .5), Dv, .7, 0, 'pads', .5)
add(heartbeat(.8), Dv + .3, .9, 0, 'drums'); add(heartbeat(.8), Dv + .85, .9, 0, 'drums')
add(reverse_swell(.9), Dv + .42, .6, 0, 'fx'); add(whoosh(.6), Dv + .75, .5, .4, 'fx')
HIT = Dv + 1.3
add(wood_crack(), HIT, 1.0, 0, 'fx'); add(impact(2.0), HIT, .9, 0, 'fx'); add(taiko_ens(1.2), HIT, 1.0, 0, 'drums'); HITS.append(HIT)
add(crowd(1.8), HIT + .05, .9, 0, 'fx', .5); add(whoosh(.5), HIT + .05, .6, .6, 'fx')
add(brass([62, 69, 74], .55, .05), Dv + 2.0, .9, 0, 'music', .4); add(crash(2.0), Dv + 2.0, .5, 0, 'drums')
add(brass([65, 72, 77], .9, .05), Dv + 2.5, 1.0, 0, 'music', .4); add(taiko_ens(1.0), Dv + 2.0, 1.0, 0, 'drums'); add(taiko_ens(1.0), Dv + 2.5, 1.0, 0, 'drums'); HITS += [Dv + 2.0, Dv + 2.5]
for ch, at in ((Dm, Dv + 2.0),): pad(ch, at, 1.1, .7, 3000)

# ---- 14: Australia: the triumph (Bb - F - C, 1 s each, full orchestra + choir) ----
Au = T['aus']
for i, ch in enumerate((Bb, F_, C_)):
    at = Au + i * 1.0
    pad(ch, at, 1.25, 1.0, 3600); lowend(ch, at, 1.0, 1.0)
    add(choir([n + 12 for n in ch], 1.3, .15, .4), at, .8, 0, 'music', .5)
    add(brass([ch[0] + 12, ch[1] + 12, ch[2] + 12], 1.0, .1), at, .55, 0, 'music', .4)
    add(taiko_ens(1.0), at, 1.0, 0, 'drums'); HITS.append(at); add(taiko(.6, 60), at + .5, .8, .3, 'drums')
    add(snare(.8), at + .5, .6, 0, 'drums')
for b, m, l in ((0, 77, .5), (.5, 81, .5), (1.0, 84, .75), (1.75, 81, .25), (2.0, 79, .9)):
    add(brass([m, m - 12], l + .05, .05), Au + b, .9, 0, 'music', .5); add(ens([m], l + .25, 4500, .04, .25), Au + b, .5, 0, 'music', .5)
add(crowd(3.0), Au, .9, 0, 'fx', .5); add(crash(2.4), Au, .5, 0, 'drums')
add(impact(1.6), Au + 1.1, .7, 0, 'fx'); add(crash(2.0), Au + 1.1, .5, 0, 'drums')     # EVER.
for k in range(10): add(celesta(84 + [0, 3, 7, 10, 12][k % 5]), Au + .2 + k * .12, .5, (-1) ** k * .5, 'music')

# ---- 17: the era: pure aggression. 16th ostinato, taiko on every beat, a braam on every cut ----
E = T['era']
ostinato(E, E + 3.0, [Dm], 1.2, True, 5200)
for k in range(6): add(taiko_ens(.9), E + k * BEAT, 1.0, 0, 'drums'); HITS.append(E + k * BEAT); add(tom(43, .6), E + k * BEAT + .25, 1.0, (-1) ** k * .4, 'drums')
for i, root in enumerate((50, 53, 57)):
    add(braam(root, 1.2), E + i, .85, 0, 'music', .5); add(impact(1.2), E + i, .7, 0, 'fx'); add(crash(1.2), E + i, .35, 0, 'drums')
    add(brass([root + 12, root + 19, root + 24], .95, .05), E + i, .5, 0, 'music', .4)
for k in range(40): add(tick(), E + 2.2 * (1 - (1 - k / 40) ** 2), .35, .3, 'fx')        # the win counter ticking up
add(roll(1.0, 1.0), E + 2.0, 1.0, 0, 'drums'); add(riser(1.0, 1.0), E + 2.0, .8, 0, 'fx')

# ---- 20: the pain: everything stops. rain, thunder, the motif alone and broken ----
Pn = T['pain']
add(thunder(2.8), Pn, 1.0, 0, 'fx'); add(rain(3.1), Pn, .45, 0, 'fx', .6)
add(ens([38, 45, 50], 3.2, 1100, .5, 1.0), Pn, .6, 0, 'pads', .6)
for b, m, l in ((0.2, 69, 1.2), (.8, 74, 1.2), (1.4, 77, 2.0), (2.2, 76, 1.2), (2.6, 74, 2.2)):
    add(piano(m, l + 1.5, .7), Pn + b, .85, -.1, 'music')
for b, m in ((0.2, 50), (1.4, 46), (2.2, 45)): add(piano(m - 12, 2.5, .5), Pn + b, .5, .1, 'music')
add(boom(2.2), Pn + 1.5, .6, 0, 'fx')                          # 2022: the armband
add(clink(), Pn + 2.45, .5, .2, 'fx')

# ---- 23: the goodbye: cello sings the motif over Bb - Gm - A ----
By = T['bye']
for i, ch in enumerate((Bb, Gm, A_)):
    at = By + i * 1.0
    pad(ch, at, 1.3, .7 + .1 * i, 2400 + 400 * i); lowend(ch, at, 1.0, .7)
    add(piano(ch[0] + 12, 1.8, .6), at, .5, .2, 'music'); add(piano(ch[2] + 12, 1.6, .45), at + .5, .4, .2, 'music')
for b, m, l in ((0, 69, .5), (.5, 74, .5), (1.0, 77, .75), (1.75, 76, .25), (2.0, 73, 1.0)):
    add(cello(m - 12, l + .25, 1.1), By + b, .9, 0, 'music', .4); add(ens([m], l + .3, 5200, .12, .3), By + b, .55, 0, 'music', .5); add(piano(m + 12, l + 1.2, .5), By + b, .35, .2, 'music')
add(choir([57, 61, 64], 1.2, .4, .5), By + 2.0, .7, 0, 'music', .5)

# ---- 26: but the fire... NEVER LEFT. full orchestra, the motif's peak, final hit ----
En = T['end']
add(reverse_swell(.45), En, .8, 0, 'fx'); add(roll(.42, 1.0), En + .02, .9, 0, 'drums'); add(riser(.45, 1.0), En, .7, 0, 'fx')
add(ens([38, 50], .45, 1500, .05, .1), En, .6, 0, 'pads')
S = En + .45
add(braam(50, 2.0), S, 1.0, 0, 'music', .5); add(impact(2.2), S, 1.0, 0, 'fx'); add(boom(), S, .8, 0, 'fx'); add(crash(3.0), S, .7, 0, 'drums')
pad(Dm, S, 1.6, 1.1, 4200); lowend(Dm, S, 1.4, 1.1)
add(choir([62, 65, 69, 74], 1.6, .08, .6), S, 1.0, 0, 'music', .5)
for b, m, l in ((0, 74, .25), (.25, 77, .25), (.5, 81, 1.0)):
    add(brass([m, m - 12, m - 24], l + .05, .04), S + b, .9, 0, 'music', .5); add(ens([m, m + 12], l + .2, 5000, .03, .2), S + b, .6, 0, 'music', .5)
for k, b in enumerate((0, .25, .5, .75, 1.0)): add(taiko_ens(1.0 if k % 2 == 0 else .7), S + b, 1.0, 0, 'drums'); HITS.append(S + b)
add(ui_bell(93), En + 1.05, .35, .3, 'fx')
F2 = S + 1.1                                                    # last hit, ring out
add(taiko_ens(1.3), F2, 1.0, 0, 'drums'); add(impact(1.0), F2, .8, 0, 'fx'); add(brass([50, 57, 62, 65], .9, .03), F2, .9, 0, 'music', .5)
add(choir([50, 57, 62, 65], .9, .05, .6), F2, .8, 0, 'music', .5); add(piano(74, 1.0, 1.0), F2, .6, 0, 'music'); add(piano(62, 1.0, .9), F2, .5, 0, 'music')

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
fi, fo = int(.02 * SR), int(.6 * SR)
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
