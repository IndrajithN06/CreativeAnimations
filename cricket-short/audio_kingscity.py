"""Score for episode 11 ("King's City 18"): original synthwave/trap open-world soundtrack + game UI sounds.
Usage: python3 audio_kingscity.py out.wav  (fully synthesized, stereo)"""
import sys, wave
import numpy as np

SR, DUR = 44100, 41.0
N = int(SR * DUR)
rng = np.random.default_rng(1118)
T = dict(load=0, m1=3.0, m2=11.0, m3=19.0, cheat=26.0, fin=31.0, pause=37.0)
BUS = {k: np.zeros((N, 2)) for k in ('drums', 'music', 'pads', 'fx', 'dry')}
KICKS = []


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
    if width:                                            # Haas widening: delayed copy on the right
        d = int(.013 * SR); k = min(N, j + d)
        BUS[bus][i + d:k, 1] += sig[: k - i - d] * gain * width


# ============================ instruments ============================
def kick(g=1.0):
    t = tv(.45); body = np.sin(2 * np.pi * np.cumsum(42 + 140 * np.exp(-t * 32)) / SR) * np.exp(-t * 6.5)
    click = hp(noise(.45), 3000) * np.exp(-t * 300) * .5
    return np.tanh((body + click) * 1.6) * g
def clap():
    t = tv(.35); n = hp(noise(.35), 900)
    e = sum(np.exp(-np.maximum(0, t - o) * 90) * (t >= o) for o in (0, .011, .022)) + np.exp(-np.maximum(0, t - .03) * 14) * (t >= .03) * .9
    return lp(n, 7000) * e * .55
def snare():
    t = tv(.3); return (hp(noise(.3), 700) * np.exp(-t * 16) * .7 + np.sin(2 * np.pi * np.cumsum(220 * np.exp(-t * 8) + 160) / SR) * np.exp(-t * 22) * .5)
def hat(open_=False, v=1.0):
    d = .35 if open_ else .06; t = tv(d); return hp(noise(d), 7000) * np.exp(-t * (9 if open_ else 70)) * .45 * v
def tom(m=45):
    t = tv(.7); return np.sin(2 * np.pi * np.cumsum(mtof(m) * (1 + .6 * np.exp(-t * 18))) / SR) * np.exp(-t * 5) * .9
def taiko(g=1.0):
    t = tv(1.2); return (np.sin(2 * np.pi * np.cumsum(52 + 70 * np.exp(-t * 14)) / SR) * np.exp(-t * 4) + lp(noise(1.2), 500) * np.exp(-t * 10) * 2.2) * g
def crash(d=2.4):
    t = tv(d); n = hp(noise(d), 4000); return (n * .6 + hp(noise(d), 9000) * .4) * np.exp(-t * 1.9) * .55
def impact(d=2.5):
    t = tv(d)
    sub = np.sin(2 * np.pi * np.cumsum(30 + 90 * np.exp(-t * 7)) / SR) * np.exp(-t * 2.2)
    body = lp(noise(d), 260) * np.exp(-t * 6) * 3.5
    air = hp(noise(d), 3000) * np.exp(-t * 3) * .35
    return np.tanh((sub * 1.2 + body + air) * 1.3)
def riser(d, top=1.0):
    t = tv(d); n = noise(d); u = (t / d) ** 2
    s = lp(n, 900) * (1 - u) + hp(n, 2500) * u                     # filter opens as it rises
    tone = np.sin(2 * np.pi * np.cumsum(120 * 2 ** (3.5 * t / d)) / SR) * .25
    return (s * .7 + tone) * (t / d) ** 2.2 * top
def reverse_swell(d):
    return crash(d)[::-1] * 1.3
def tape_rewind(d):
    t = tv(d); f = 900 + 700 * np.sin(2 * np.pi * 11 * t) * (1 - t / d) + 1400 * (t / d)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .5 + hp(noise(d), 3000) * .3) * env(d, .03, .03)


def saw(f, t, det=0.0, ph=0.0):
    return 2 * ((f * 2 ** (det / 12) * t + ph) % 1) - 1
def supersaw(midis, d, cutoff=2200, vol=1.0):
    t = tv(d); s = np.zeros(len(t)); r = np.random.default_rng(len(midis) + int(d * 100))
    for m in midis:
        for det in (-.18, -.11, -.05, 0, .05, .11, .18):
            s += saw(mtof(m), t, det, r.random())
    s = lp(s / (7 * len(midis)), cutoff)
    return s * env(d, .02, .15) * vol * .9
def pluck(m, d=.4, bright=3500):
    t = tv(d); x = saw(mtof(m), t) + .5 * saw(mtof(m), t, .08)
    return (lp(x, bright) * np.exp(-t * 14) + lp(x, 700) * np.exp(-t * 6) * .6) * env(d, .002, .05) * .45
def lead(m, d, vol=1.0):
    t = tv(d); vib = 1 + .006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / .3)
    ph = np.cumsum(mtof(m) * vib) / SR
    x = (2 * (ph % 1) - 1) + .6 * (2 * ((ph * 1.003) % 1) - 1) + .35 * np.sin(2 * np.pi * ph * .5)
    return lp(x, 3200) * env(d, .015, .12) * .32 * vol
def subbass(m, d, vol=1.0):
    t = tv(d); f = mtof(m)
    return (np.sin(2 * np.pi * f * t) + .25 * np.tanh(3 * np.sin(2 * np.pi * f * 2 * t))) * env(d, .01, .08) * .55 * vol
def piano(m, d, vel=1.0):
    t = tv(d); f0 = mtof(m); s = np.zeros(len(t))
    for h, a in ((1, 1), (2, .42), (3, .18), (4, .08), (5, .04), (6, .02)):
        s += a * np.sin(2 * np.pi * f0 * h * (1 + .00035 * h * h) * t) * np.exp(-t * (.55 + h * .55))
    hammer = lp(noise(d), 2500) * np.exp(-t * 90) * .06
    return (s + hammer) * np.minimum(1, t / .006) * vel * .42
def strings(midis, d, cutoff=2400):
    t = tv(d); s = np.zeros(len(t))
    for i, m in enumerate(midis):
        for det in (-.06, .06):
            vib = 1 + .004 * np.sin(2 * np.pi * (5 + i * .17 + det) * t) * np.minimum(1, t / 1.0)
            s += 2 * ((np.cumsum(np.full(len(t), mtof(m) * 2 ** (det / 12)) * vib) / SR) % 1) - 1
    return lp(s / (2 * len(midis)), cutoff) * env(d, .45, .7) * .5
def brass(midis, d):
    t = tv(d); s = np.zeros(len(t))
    for m in midis:
        for det in (-.07, .07): s += saw(mtof(m), t, det)
    bright = lp(s, 600 + 2200 * np.minimum(1, t / .25).mean())
    return bright / len(midis) * env(d, .06, .2) * .42
def choir(midis, d):
    t = tv(d); s = np.zeros(len(t))
    for m in midis:
        f0 = mtof(m)
        for h in range(1, 14):
            fh = f0 * h
            amp = np.exp(-((fh - 700) / 240) ** 2) + .7 * np.exp(-((fh - 1100) / 280) ** 2) + .25 * np.exp(-((fh - 2500) / 450) ** 2) + .12 / h
            s += amp * np.sin(2 * np.pi * fh * t * (1 + .0045 * np.sin(2 * np.pi * 5.1 * t)))
    return s / len(midis) * env(d, .5, .8) * .16
def pizz(m, d=.3):
    t = tv(d); f = mtof(m); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 18) * env(d, .002, .04) * .5
def bell(m=79, d=2.5):
    t = tv(d); f = mtof(m)
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * dk) for k, a, dk in ((1, 1, 1.4), (2.76, .5, 2.6), (5.4, .25, 4), (8.9, .12, 6))) * .3
def crowd(d):
    t = tv(d); n = noise(d); b = smooth(n, 8) - smooth(n, 60)
    return b * (1 + .2 * np.sin(2 * np.pi * 2.7 * t)) * np.minimum(1, t / .4) * np.clip((d - t) / .8, 0, 1) * 2.2
def rain(d):
    n = noise(d); return hp(n, 4000) * .25 + (smooth(n, 4) - smooth(n, 40)) * .35
def whoosh(d=.45):
    t = tv(d); n = noise(d); return (smooth(n, 6) - smooth(n, 40)) * np.sin(np.pi * t / d) ** 2 * 2.0
def slide_whistle(d=.45, up=False):
    t = tv(d); f = (600 + 900 * t / d) if up else (1500 - 900 * t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * .35
def heartbeat():
    out = np.zeros(int(.6 * SR)); a = taiko(.5)[: int(.4 * SR)]; out[:len(a)] += a; i = int(.17 * SR); out[i:i + len(a)] += a[: len(out) - i] * .6
    return out
def blip(m, d=.06):
    t = tv(d); return np.sign(np.sin(2 * np.pi * mtof(m) * t)) * np.exp(-t * 25) * .2
def firework():
    t = tv(1.0); return lp(noise(1.0), 1200) * np.exp(-t * 14) * 1.2 + hp(noise(1.0), 5000) * np.exp(-t * 3.5) * .25 * (np.sin(2 * np.pi * 21 * t) > .2)


# ============================ harmony ============================
D_, BM, G_, A_ = [62, 66, 69, 74], [59, 62, 66, 71], [55, 59, 62, 67], [57, 61, 64, 69]
PROG = [D_, BM, G_, A_]
ROOT = [38, 35, 43, 45]
MEL = [(0, 78, 1), (1, 76, .5), (1.5, 78, .5), (2, 81, 1.5), (3.5, 79, .5), (4, 78, 1), (5, 76, 1), (6, 74, 2),
       (8, 71, 1), (9, 74, .5), (9.5, 76, .5), (10, 78, 1.5), (11.5, 81, .5), (12, 79, 1), (13, 78, 1), (14, 76, 1), (15, 74, 1)]


def groove(start, end, bpm=128, vol=1.0, melody=True, full=True, filt=1.0, mel_vol=1.0):
    """modern anthem groove; filt<1 = filtered intro"""
    b = 60 / bpm; t0, beat = start, 0
    while t0 < end - .02:
        bar, bb = beat // 4, beat % 4
        KICKS.append(t0)
        add(lp(kick(), 400 + 9000 * filt) if filt < 1 else kick(), t0, .62 * vol, 0, 'drums')
        if full and bb in (1, 3): add(clap(), t0, .75 * vol, 0, 'drums', .4)
        for k in range(4):
            if full or k == 2: add(hat(v=(1 if k == 2 else .55)), t0 + k * b / 4, .55 * vol * filt, .3, 'drums')
        if full and bb == 3: add(hat(True), t0 + b / 2, .35 * vol, -.3, 'drums')
        ch = PROG[bar % 4]
        if bb == 0:
            add(supersaw(ch, 4 * b, 1100 + 3200 * filt), t0, 1.05 * vol, 0, 'pads', .8)
            add(subbass(ROOT[bar % 4], 4 * b - .05), t0, .36 * vol, 0, 'music')
        for k in range(2):                                   # off-beat bass pulse
            add(subbass(ROOT[bar % 4] + 12, b * .4, .5), t0 + b / 2, .32 * vol * (k == 0), 0, 'music')
        arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[3] + 12]
        for k in range(4): add(pluck(arp[(beat * 4 + k) % 4], .3, 1800 + 3000 * filt), t0 + k * b / 4, .6 * vol, -.45 + .3 * k, 'music')
        if melody:
            for bt, m, ln in MEL:
                if int(bt) == beat % 16: add(lead(m, ln * b + .05, mel_vol), t0 + (bt - int(bt)) * b, 1.15 * vol, .1, 'music', .3)
        beat += 1; t0 += b


# ---- gag sounds ----
def clonk():
    t = tv(.7); o = sum(a * np.sin(2 * np.pi * fr * t) * np.exp(-t * k) for fr, a, k in ((520, 1, 9), (1310, .6, 12), (2230, .4, 16))) * .6
    kk = kick(.5); o[:len(kk)] += kk * .5; return o
def boing(d=.6):
    t = tv(d); f = 160 + 340 * np.exp(-t * 6) * (1 + .3 * np.sin(2 * np.pi * 14 * t)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * .6
def splash():
    t = tv(.6); n = noise(.6); return (lp(n, 3000) - lp(n, 300)) * np.exp(-t * 7) * 1.5

# ============================ game sounds ============================
def ui_beep(m=84, d=.08):
    t = tv(d); return np.sin(2 * np.pi * mtof(m) * t) * np.exp(-t * 30) * .5 + np.sign(np.sin(2 * np.pi * mtof(m + 12) * t)) * np.exp(-t * 60) * .12
def key_click():
    t = tv(.05); return lp(hp(noise(.05), 1200), 5000) * np.exp(-t * 120) * .45
def horn(m=62, d=.35):
    t = tv(d); return np.tanh(3 * (np.sign(np.sin(2 * np.pi * mtof(m) * t)) * .5 + np.sign(np.sin(2 * np.pi * mtof(m + 4) * t)) * .5)) * env(d, .01, .05) * .2
def siren(d):
    t = tv(d); f = np.where((t * 2.5) % 1 < .5, 880, 660); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .02, .1) * .25
def glass():
    t = tv(1.2); n = hp(noise(1.2), 3000)
    return n * np.exp(-t * 9) * .7 + sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * k) for fr, k in ((3200, 6), (4100, 8), (5300, 9), (2700, 5))) * .2
def bat_crack():
    t = tv(.5); return hp(noise(.5), 1500) * np.exp(-t * 55) * 1.2 + np.sin(2 * np.pi * 950 * t) * np.exp(-t * 30) * .6 + np.sin(2 * np.pi * 420 * t) * np.exp(-t * 16) * .3
def moo():
    t = tv(1.0); f = 140 + 30 * np.sin(np.pi * t)
    x = 2 * ((np.cumsum(f) / SR) % 1) - 1; return lp(x, 900) * env(1.0, .15, .3) * .7
def growl(d):
    t = tv(d); f = 90 * (1 + .1 * np.sin(2 * np.pi * 6 * t)); x = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return lp(np.tanh((x + lp(noise(d), 600) * .5) * 2), 1400) * env(d, .03, .3) * np.exp(-t * 1.2) * .9
def eight08(m, d, glide=0):
    t = tv(d); f = mtof(m) * 2 ** (glide * np.minimum(1, t / .12) / 12)
    return np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(d, .005, .12) * np.exp(-t * .9) * .6

SW_PROG = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]   # Am F G Em
SW_ROOT = [33, 29, 31, 28]
SW_ARP = [69, 72, 76, 79, 76, 72]
def synthwave(start, end, bpm=96, vol=1.0, filt=1.0, hats=True, arp=True, eight=True):
    b = 60 / bpm; t0, beat = start, 0
    while t0 < end - .02:
        bar, bb = beat // 4, beat % 4
        if bb == 0 or (bb == 2 and bar % 2): KICKS.append(t0); add(kick(), t0, .5 * vol, 0, 'drums')
        if bb == 2: add(clap(), t0, .8 * vol, 0, 'drums', .4); add(snare() * .5, t0, .5 * vol, 0, 'drums')
        if hats:
            for k in range(4 if bar % 4 != 3 or bb < 3 else 8):
                n = 4 if bar % 4 != 3 or bb < 3 else 8
                add(hat(v=.7 if k % 2 == 0 else .45), t0 + k * b / n, .5 * vol * filt, .3, 'drums')
        ch = SW_PROG[bar % 4]
        if bb == 0:
            add(supersaw(ch + [ch[0] + 12], 4 * b, 1200 + 2800 * filt), t0, 1.15 * vol, 0, 'pads', .8)
            if eight: add(eight08(SW_ROOT[bar % 4] + 12, 4 * b * .9, 0), t0, .32 * vol, 0, 'music')
        if arp:
            for k in range(2): add(pluck(SW_ARP[(beat * 2 + k) % 6] + (ch[0] - 57), .28, 1500 + 3200 * filt), t0 + k * b / 2, .75 * vol, -.4 + .8 * k, 'music')
        beat += 1; t0 += b


# ---- open-world crime-game style theme (original): swung hip-hop beat, 808 slides, Rhodes, whistle lead ----
def rhodes(midis, d, bright=1.0):
    t = tv(d); o = np.zeros(len(t))
    for m in midis:
        f = mtof(m)
        o += (np.sin(2 * np.pi * f * t + .8 * bright * np.sin(2 * np.pi * f * t) * np.exp(-t * 3)) +
              .25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 2))
    trem = 1 + .18 * np.sin(2 * np.pi * 4.2 * t)
    return o / len(midis) * env(d, .006, .4) * np.exp(-t * .55) * trem * .55
def whistle(notes, b):        # [(beat, midi, dur_beats)] -> gliding sine lead with vibrato + breath
    last = notes[-1]; d = (last[0] + last[2]) * b + .3; t = tv(d)
    f = np.full(len(t), mtof(notes[0][1])); a = np.zeros(len(t)); prev = mtof(notes[0][1])
    for bt, m, du in notes:
        i, j = int(bt * b * SR), min(len(t), int((bt + du) * b * SR)); tt = t[i:j] - t[i]
        f[i:j] = prev + (mtof(m) - prev) * np.minimum(1, tt / .06); prev = mtof(m)
        a[i:j] = np.minimum(1, tt / .03) * np.minimum(1, (du * b - tt) / .05).clip(0)
    vib = 1 + .009 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / .4)
    x = np.sin(2 * np.pi * np.cumsum(f * vib) / SR) + .06 * np.sin(4 * np.pi * np.cumsum(f * vib) / SR)
    return (x + hp(noise(d), 3000) * .03) * smooth(a, 200)[:len(t)] * .4
def crackle(d):
    x = np.zeros(len(tv(d))); idx = rng.integers(0, len(x), int(d * 40)); x[idx] = rng.uniform(-1, 1, len(idx))
    return hp(x, 1500) * .5 + lp(noise(d), 200) * .04

GF_PROG = [[60, 63, 67, 70], [56, 60, 63, 65], [55, 58, 62, 65], [55, 59, 62, 65]]   # Cm7 Fm7/Ab Gm7 G7
GF_ROOT = [36, 41, 43, 43]
GF_808 = [[(0, 36, 1.5, 0), (1.75, 36, .5, 0), (2.5, 34, 1.5, 2)], [(0, 41, 2.5, 0), (2.75, 39, 1.0, 0)],
          [(0, 43, 1.5, 0), (2.0, 38, .75, 0), (3.0, 43, 1.0, 0)], [(0, 43, 2.0, 0), (2.5, 31, 1.5, 12)]]
GF_LEAD = [[(0, 79, 1.5), (1.5, 82, .5), (2, 84, 1), (3, 82, .5), (3.5, 79, .5)],
           [(0, 80, 2), (2, 77, 1), (3, 75, 1)],
           [(0, 74, .5), (.5, 77, .5), (1, 79, 1.5), (2.5, 82, .5), (3, 79, 1)],
           [(0, 78, 1.5), (1.5, 79, .5), (2, 74, 2)]]
def synthwave(start, end, bpm=92, vol=1.0, filt=1.0, hats=True, arp=True, eight=True, chase=False):
    bpm = 92; b = 60 / bpm; sw = b / 4 * .16              # one tempo for the whole theme, swung 16ths
    t0, beat = start, 0
    add(crackle(end - start), start, .5 * vol, 0, 'fx', .6)
    while t0 < end - .02:
        bar, bb = beat // 4, beat % 4
        if bb == 0 or (bb == 1 and bar % 2 == 0) or (bb == 2 and bar % 2):
            tk = t0 + (b * .75 if bb == 1 else 0)
            if tk < end: KICKS.append(tk); add(kick(1.1), tk, .6 * vol, 0, 'drums')
        if bb in (1, 3):
            add(snare(), t0, .75 * vol, 0, 'drums', .3); add(clap(), t0 + .012, .55 * vol, 0, 'drums', .5)
        if hats:
            n = 4 if (chase or (bar % 4 == 3 and bb == 3)) else 2
            if chase and bb == 3 and bar % 2: n = 8
            for k in range(n):
                off = k * b / n + (sw if (n == 4 and k % 2) else 0)
                add(hat(v=.75 if k % 2 == 0 else .4), t0 + off, .45 * vol * (.6 + .4 * filt), .35, 'drums')
            if bb == 3 and bar % 2 == 0: add(hat(True, .5), t0 + b / 2, .3 * vol, -.3, 'drums')
        ch = GF_PROG[bar % 4]
        if bb == 0:
            add(lp(rhodes(ch, 4 * b, .6 + .4 * filt), 900 + 3000 * filt), t0, .9 * vol, 0, 'music', .7)
            if eight:
                for bt, m, du, gl in GF_808[bar % 4]:
                    if t0 + bt * b < end: add(eight08(m + 12, du * b, gl), t0 + bt * b, .42 * vol, 0, 'music')
            if arp and bar % 4 in (0, 1, 2, 3) and t0 + 4 * b <= end + .3:
                add(lp(whistle(GF_LEAD[bar % 4], b), 2500 + 4000 * filt), t0, .5 * vol, .15, 'music', .3)
        beat += 1; t0 += b

# ============================ SCORE ============================
# ---- loading screen ----
add(impact(1.8), 0.02, .8, 0, 'fx')
add(rhodes([48, 60, 63, 67, 70], 3.0), .05, 1.0, 0, 'music', .8); add(lp(eight08(36, 2.6, 0), 3000), .05, .5, 0, 'music')
add(choir([60, 67, 72], 2.8), .1, .5, 0, 'music', .5)
add(whistle([(0, 79, 1), (1, 82, .5), (1.5, 84, 2)], 60 / 92), .5, .5, .15, 'music', .3)
add(riser(1.2, .8), 1.6, .6, 0, 'fx')
add(ui_beep(88), 2.75, .6, 0, 'fx'); add(ui_beep(93, .12), 2.85, .6, 0, 'fx')

# ---- mission 1: gully cricket, the window, the aunty chase ----
M1 = T['m1']
add(whoosh(.4), M1 - .1, .5, -.3, 'fx'); add(ui_beep(81, .12), M1 + .1, .4, 0, 'fx')
synthwave(M1, M1 + 4.0, 96, .9, .6)
add(lp(bat_crack(), 6000), M1 + 2.0, .45, -.2, 'fx'); add(whoosh(.5), M1 + 2.1, .5, .3, 'fx')
add(glass(), M1 + 2.8, .6, .4, 'fx'); add(impact(.8) * .5, M1 + 2.8, .45, .3, 'fx')
add(siren(1.2), M1 + 3.0, .7, 0, 'fx')
add(growl(.8) * .6, M1 + 3.2, .5, .4, 'fx')
synthwave(M1 + 4.0, T['m2'] - .1, 132, 1.0, 1.0, chase=True)                     # the chase
for k in range(16): add(kick(.35), M1 + 4.0 + k * .24, .3, -.4 if k % 2 else .4, 'drums')   # running feet

# ---- mission 2: traffic ----
M2 = T['m2']
add(whoosh(.4), M2 - .1, .5, -.3, 'fx'); add(ui_beep(81, .12), M2 + .1, .4, 0, 'fx')
synthwave(M2, M2 + 3.5, 96, .55, .35, True, False)
for k, (tt, m, p) in enumerate(((.5, 60, -.6), (.9, 64, .5), (1.4, 58, 0), (1.8, 67, -.3), (2.3, 62, .6), (2.7, 60, -.5), (3.1, 65, .2))): add(horn(m), M2 + tt, .8, p, 'fx')
add(lp(noise(3.5), 300) * .4, M2, .6, 0, 'fx')
add(riser(.6, .9), M2 + 2.9, .6, 0, 'fx')
synthwave(M2 + 3.5, T['m3'] - .1, 132, 1.0, 1.0, chase=True)
add(moo(), M2 + 4.7, .8, .3, 'fx'); add(boing(), M2 + 4.75, .7, 0, 'fx')
add(whoosh(.6), M2 + 7.0, .9, .4, 'fx'); add(impact(1.2), M2 + 7.4, .8, 0, 'fx')

# ---- mission 3: the sledge, the choice, the roar ----
M3 = T['m3']
add(whoosh(.4), M3 - .1, .5, -.3, 'fx'); add(ui_beep(81, .12), M3 + .1, .4, 0, 'fx')
add(strings([48, 55, 60], 2.6, 900), M3 + .1, .7, 0, 'music', .5)
for k in range(5): add(taiko(.4), M3 + .3 + k * .5, .5, 0, 'drums')
add(ui_beep(76, .1), M3 + .8, .4, .3, 'fx')
add(ui_beep(72, .15), M3 + 2.6, .7, 0, 'fx'); add(ui_beep(79, .15), M3 + 2.75, .7, 0, 'fx')
for k in range(int((4.4 - 3.1) * 12)): add(key_click(), M3 + 3.1 + k / 12, .7, .3, 'fx'); add(ui_beep(84 + (k % 3), .04) * .4, M3 + 3.1 + k / 12, .7, .3, 'fx')
add(riser(1.0, 1.0), M3 + 3.4, .7, 0, 'fx')
R0 = M3 + 4.4
add(impact(2.4), R0, 1.0, 0, 'fx'); add(crash(), R0, .8, 0, 'drums', .5); add(growl(1.6), R0, .9, 0, 'fx'); add(crowd(2.5), R0, .5, 0, 'fx')
synthwave(R0, T['cheat'] - .05, 132, 1.0, 1.0, chase=True)
for k, m in enumerate((72, 76, 79, 84, 88, 91)): add(ui_beep(m, .07), R0 + 1.2 + k * .06, .55, 0, 'fx')   # KINGMODE

# ---- cheat code + player 2 ----
C = T['cheat']
add(lp(noise(2.4), 500) * .2, C, .5, 0, 'fx')
add(strings([60, 67, 72], 2.4, 1200), C, .45, 0, 'music', .5)
for k in range(5): add(key_click() * 1.5, C + .3 + k * .3, .9, 0, 'fx'); add(ui_beep(84, .05), C + .3 + k * .3, .3, 0, 'fx')
for k, m in enumerate((79, 84, 88)): add(ui_beep(m, .12), C + 2.0 + k * .1, .6, 0, 'fx')
add(impact(1.6), C + 2.4, .8, 0, 'fx'); add(bell(91, 2.0), C + 2.45, .6, .3, 'fx'); add(choir([67, 72, 75], 2.0), C + 2.4, .6, 0, 'music', .5)
synthwave(C + 2.4, T['fin'] - .05, 120, .95, 1.0)

# ---- final mission: last ball, slow-mo, six, mission complete ----
F = T['fin']
add(whoosh(.4), F - .1, .5, -.3, 'fx'); add(ui_beep(81, .12), F + .1, .4, 0, 'fx')
add(strings([48, 55, 60, 63], 2.0, 1200), F, .7, 0, 'music', .5)
for k in range(4): add(heartbeat(), F + .2 + k * .45, .8, 0, 'drums')
add(lp(reverse_swell(.8), 5000), F + 1.2, .6, 0, 'fx')
add(lp(bat_crack(), 6000), F + 2.0, .5, 0, 'fx'); add(impact(2.4), F + 2.0, .75, 0, 'fx'); add(crowd(4.5), F + 2.05, .6, 0, 'fx')
add(whoosh(.6), F + 2.1, .8, .5, 'fx')
synthwave(F + 2.6, T['pause'] + 4.0, 120, 1.0, 1.0)
add(crash(), F + 2.6, .8, 0, 'drums', .5); add(choir([60, 67, 72, 75], 2.5), F + 2.6, .7, 0, 'music', .5)
for k, m in enumerate((75, 79, 82, 87)): add(brass([m, m - 12], .3 if k < 3 else 1.0), F + 3.4 + k * .14, .55, 0, 'music')   # mission complete fanfare
for k in range(14): add(ui_beep(96, .03), F + 3.7 + k * .075, .25, .4, 'fx')                                             # aura counter

# ---- pause menu ----
P = T['pause']
add(whoosh(.35)[::-1], P - .3, .5, 0, 'fx'); add(ui_beep(74, .15), P, .7, 0, 'fx')
add(ui_beep(81, .06), P + .9, .6, 0, 'fx'); add(ui_beep(81, .06), P + 1.5, .6, 0, 'fx')
add(ui_beep(88, .1), P + 2.1, .8, 0, 'fx'); add(key_click() * 2, P + 2.1, .8, 0, 'fx'); add(bell(91, 2.2), P + 2.15, .8, .3, 'fx')
add(whistle([(0, 84, .5), (.5, 82, .5), (1, 79, 2)], 60 / 92), P + 2.3, .5, .15, 'music', .3)

add(whoosh(.5), P + 1.2, .6, 0, 'fx'); add(eight08(31, 1.6, 12), P + 1.8, .9, 0, 'music'); add(kick(1.3), P + 1.8, .8, 0, 'drums')   # thug-life shades drop

# ============================ MIX ============================
t_all = np.arange(N) / SR
pump = np.ones(N)                                         # sidechain the pads to the kick
for tk in KICKS:
    i = int(tk * SR); j = min(N, i + int(.3 * SR))
    if i < N: pump[i:j] = np.minimum(pump[i:j], 1 - .62 * np.exp(-(t_all[i:j] - tk) / .09))
BUS['pads'] *= pump[:, None]


def ir(seed, rt, bright):
    r = np.random.default_rng(seed); t = tv(rt)
    x = r.standard_normal(len(t)) * np.exp(-t * 6.9 / rt); x = lp(x, bright); x[: int(.015 * SR)] = 0
    return x / np.sqrt((x ** 2).sum())
def conv(x, h):
    n = len(x) + len(h); nf = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(h, nf), nf)[: len(x)]
def verb(bus, rt, bright, wet):
    x = BUS[bus]; l, r = conv(x[:, 0], ir(11, rt, bright)), conv(x[:, 1], ir(12, rt, bright))
    return x + np.stack([l, r], 1) * wet

drums = verb('drums', .8, 6000, .14)
music = verb('music', 2.6, 5500, .38) + verb('pads', 2.0, 5000, .25)
fx = verb('fx', 1.6, 7000, .22)
mix = drums * 1.0 + music * .9 + fx * .8
# pause menu: the game music goes muffled
pi = int(T['pause'] * SR); fadeN = int(.25 * SR)
muff = np.stack([hp(lp(mix[:, 0], 1100), 140), hp(lp(mix[:, 1], 1100), 140)], 1) * 1.5
w_ = np.zeros(N); w_[pi:pi + fadeN] = np.linspace(0, 1, fadeN); w_[pi + fadeN:] = 1
mix = mix * (1 - w_[:, None]) + muff * w_[:, None]
# glue compression (stereo-linked, 30 ms window, 3:1 above threshold)
lvl = np.sqrt(smooth(mix.mean(1) ** 2, .03 * SR)[:N] + 1e-9)
thr = np.percentile(lvl, 50)
gain = np.where(lvl > thr, (lvl / thr) ** (1 / 4 - 1), 1.0)
gain = smooth(gain, .01 * SR)[:N]
mix *= gain[:, None]
mix = mix + .18 * np.stack([hp(mix[:, 0], 7000), hp(mix[:, 1], 7000)], 1)       # air shelf
fi, fo = int(.02 * SR), int(.5 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]; mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
pk = np.percentile(np.abs(mix), 99.95)
mix = np.tanh(mix / pk * 1.4) / np.tanh(1.4)
mix = mix / np.max(np.abs(mix)) * .89
# look-ahead peak limiter (5 ms window, smoothed release) so the AAC encoder never overshoots
from numpy.lib.stride_tricks import sliding_window_view
W = int(.005 * SR); pk = np.abs(mix).max(1); pk = np.pad(pk, (W // 2, W - W // 2 - 1), mode='edge')
env = sliding_window_view(pk, W).max(1)
g = np.minimum(1.0, .7 / (env + 1e-9)); g = np.pad(g, (W // 2, W - W // 2 - 1), mode='edge'); g = sliding_window_view(g, W).min(1)
g = smooth(g, int(.004 * SR))[:N]
mix = mix * g[:, None] / .7 * .62
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("wrote", sys.argv[1])
