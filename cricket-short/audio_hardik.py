"""Score for episode 12 ("Booed -> Beloved"): boos, a trap training arc, a heartbeat final over and an emotional orchestral win.
Usage: python3 audio_hardik.py out.wav  (fully synthesized, stereo)"""
import sys, wave
import numpy as np

SR, DUR = 44100, 28.0
N = int(SR * DUR)
rng = np.random.default_rng(3333)
T = dict(boo=0, troll=1.8, train=4.0, setup=7.0, last=10.0, ball=11.2, catch=13.0, caught=15.8, win=16.4, hug=17.8, parade=20.0, hair=22.2, sub=25.5)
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
def boo_crowd(d, n=26):                      # a stadium of low "boooo" voices: detuned buzzy tones through an "oo" formant
    t = tv(d); o = np.zeros(len(t))
    for i in range(n):
        f0 = rng.uniform(95, 190); vib = 1 + .02 * np.sin(2 * np.pi * rng.uniform(4, 6) * t + rng.uniform(0, 6)); drift = 1 - .06 * t / d
        x = 2 * ((np.cumsum(f0 * vib * drift) / SR) % 1) - 1
        o += x * np.minimum(1, t / rng.uniform(.08, .3))
    o = lp(lp(o, 700), 900) / n
    return (o * 2.2 + lp(noise(d), 1200) * .12) * env(d, .05, .4)
def pop():
    t = tv(.12); return np.sin(2 * np.pi * (900 - 3000 * t) * t) * np.exp(-t * 40) * .8 + hp(noise(.12), 3000) * np.exp(-t * 60) * .3
def thud():
    t = tv(.25); return np.sin(2 * np.pi * (110 - 60 * t) * t) * np.exp(-t * 22) + lp(noise(.25), 900) * np.exp(-t * 30) * .4
def shutter():
    t = tv(.18); return hp(noise(.18), 2500) * (np.exp(-t * 80) + .7 * np.exp(-np.abs(t - .08) * 120)) * .6
def chime(m, d=1.2):
    t = tv(d); return (np.sin(2 * np.pi * mtof(m) * t) + .3 * np.sin(2 * np.pi * mtof(m + 19) * t)) * np.exp(-t * 4) * .5
def trap(start, end, bpm=140, vol=1.0):          # half-time trap: 808, snappy snare on 3, rolling hats
    b = 60 / bpm; t0, beat = start, 0
    roots = [38, 38, 41, 36]
    while t0 < end - .02:
        bar, bb = beat // 4, beat % 4
        if bb == 0 or (bb == 1 and bar % 2): KICKS.append(t0); add(kick(1.2), t0, .65 * vol, 0, 'drums')
        if bb == 0: add(eight08(roots[bar % 4] + 12, 4 * b * .9, 0 if bar % 2 else -2), t0, .5 * vol, 0, 'music')
        if bb == 2: add(snare(), t0, .9 * vol, 0, 'drums', .3); add(clap(), t0 + .01, .6 * vol, 0, 'drums', .5)
        n = 6 if bb == 3 and bar % 2 else 2
        for k in range(n): add(hat(v=.8 if k % 2 == 0 else .5), t0 + k * b / n, .45 * vol, .3, 'drums')
        if bb == 0: add(brass([62 + (roots[bar % 4] - 38), 69 + (roots[bar % 4] - 38)], .22), t0, .45 * vol, 0, 'music'); add(brass([62 + (roots[bar % 4] - 38), 69 + (roots[bar % 4] - 38)], .22), t0 + b * .75, .35 * vol, 0, 'music')
        beat += 1; t0 += b

# ---- 0: the boos (hook) ----
for k in range(3): add(chime(76 + k * 4, .4) * .6, .5 + k * .06, .35, .3, 'fx')        # teaser pill pops in
add(impact(1.6), 0.0, .9, 0, 'fx')
add(boo_crowd(3.0), 0.0, 1.0, -.2, 'fx', .6); add(boo_crowd(3.0, 18), .05, .8, .3, 'fx', .6)
add(crowd(3.0) * .4, 0.0, .5, 0, 'fx')
add(strings([38, 45, 50], 4.0, 700), 0.0, .7, 0, 'pads', .5)
for k in range(4): add(taiko(.5), .1 + k * .45, .45, 0, 'drums')
add(thud(), .5, .8, 0, 'fx'); add(pop(), .6, .6, -.3, 'fx'); add(brass([50, 57], .3), .4, .4, 0, 'music')   # captain badge
# ---- 1.8: trolled online ----
Tr = T['troll']
for k in range(6): add(ui_beep(84 + (k % 3) * 2, .07), Tr + .05 + k * .13, .55, (-1) ** k * .3, 'fx'); add(key_click(), Tr + .05 + k * .13, .4, 0, 'fx')
add(lp(boo_crowd(1.2), 500) * .5, Tr, .5, 0, 'fx')
add(whoosh(.4), Tr + 1.05, .7, 0, 'fx')                                       # phone locked, shades drop
add(eight08(26, 1.4, 12), Tr + 1.45, .8, 0, 'music'); add(kick(1.3), Tr + 1.45, .7, 0, 'drums')
add(rhodes([50, 57, 60, 65], 1.2), Tr + 1.45, .7, 0, 'music', .6)
for i in range(2): add(boing(.4), Tr + 1.5 + i * .3, .5, (-1) ** i * .5, 'fx')
# ---- 4: training arc ----
R = T['train']
add(impact(1.4), R, .9, 0, 'fx'); add(crash(), R, .7, 0, 'drums', .5)
trap(R, T['setup'] - .05, 140, 1.0)
for c in (1.0, 2.0): add(whoosh(.3), R + c - .1, .6, 0, 'fx')
add(glass() * .5, R + 1.78, .5, 0, 'fx'); add(thud(), R + 1.78, .7, 0, 'fx')
for k in range(5): add(chime(88 + k % 3 * 3, .5), R + 2.1 + k * .17, .25, (-1) ** k * .4, 'fx')
# ---- 7: the final: their danger man on fire, then the big wicket ----
Su = T['setup']
add(crowd(1.3) * .9, Su, .7, 0, 'fx'); add(strings([38, 44, 50], 1.3, 1200), Su, .6, 0, 'pads', .5)
for k in range(2): add(lp(bat_crack(), 6000), Su + .15 + k * .62, .5, (-1) ** k * .3, 'fx'); add(whoosh(.5), Su + .2 + k * .62, .5, (-1) ** k * .4, 'fx')
for k in range(4): add(taiko(.6), Su + k * .32, .5, 0, 'drums')
add(heartbeat(), Su + 1.35, .9, 0, 'drums'); add(heartbeat(), Su + 1.8, .9, 0, 'drums')
add(whoosh(.3), Su + 1.7, .5, 0, 'fx'); add(lp(bat_crack(), 3000) * .6, Su + 1.95, .5, 0, 'fx')       # the edge
add(impact(1.6), Su + 2.2, 1.0, 0, 'fx'); add(crash(), Su + 2.2, .7, 0, 'drums', .5); add(growl(.8), Su + 2.2, .6, 0, 'fx')
add(brass([50, 57, 62], .6), Su + 2.2, .55, 0, 'music'); add(crowd(.8) * 1.2, Su + 2.2, .7, 0, 'fx')
# ---- 10: last over: silence + heartbeat ----
L = T['last']
add(reverse_swell(.5), L - .5, .5, 0, 'fx')
add(strings([38, 45], 1.2, 500), L, .6, 0, 'pads', .4)
for k in range(3): add(heartbeat(), L + .05 + k * .4, 1.0, 0, 'drums')
add(bell(86, 1.2), L + .6, .35, .3, 'fx')
# ---- 11.2: the delivery ----
B = T['ball']
for k in range(6): add(thud() * .5, B + k * .15, .5, -.2, 'fx')
add(whoosh(.4), B + .85, .7, .2, 'fx')
add(lp(bat_crack(), 6000), B + 1.35, .6, .2, 'fx'); add(impact(1.0) * .5, B + 1.35, .5, 0, 'fx')
add(crowd(1.6), B + 1.4, .7, 0, 'fx'); add(riser(.6, .8), B + 1.2, .5, 0, 'fx')
add(whoosh(.5), B + 1.4, .6, .4, 'fx')
# ---- 13: the boundary catch ----
Cc = T['catch']
for k in range(12): add(strings([50 + (k % 4 == 3) * 2, 57], .22, 2500) * .8, Cc + k * .25, .45, (-1) ** k * .3, 'music')
for k in range(12): add(kick(.6), Cc + k * .25, .25, 0, 'drums')
add(crowd(3.4) * 1.1, Cc, .8, 0, 'fx')
add(whoosh(.4), Cc + .72, .6, 0, 'fx')                                   # the leap
add(thud(), Cc + .95, .9, .3, 'fx'); add(pop() * .4, Cc + .95, .4, .3, 'fx')
add(thud() * .6, Cc + 1.08, .6, .3, 'fx')                                # lands inside
add(whoosh(.3), Cc + 1.18, .5, .2, 'fx')                                 # toss
add(whoosh(.4), Cc + 1.25, .6, .4, 'fx'); add(thud() * .6, Cc + 1.55, .6, .5, 'fx')   # jump out, land
add(riser(1.0, 1.0), Cc + 1.45, .6, 0, 'fx')
add(whoosh(.4), Cc + 1.9, .6, -.2, 'fx'); add(thud() * .6, Cc + 2.22, .6, 0, 'fx')    # jump back in
add(thud(), Cc + 2.45, 1.0, 0, 'fx')
# ---- 15.8: CAUGHT ----
Cg = T['caught']
add(impact(2.0), Cg, 1.0, 0, 'fx'); add(crash(), Cg, .8, 0, 'drums', .5); add(crowd(.7) * 1.3, Cg, .9, 0, 'fx')
add(brass([62, 69, 74], .5), Cg, .6, 0, 'music')
# ---- 16.4: India win -> the hug -> the home crowd flips ----
W = T['win']
add(impact(1.6), W, .8, 0, 'fx'); add(crowd(5.8) * 1.2, W, .8, 0, 'fx', .5)
for k in range(10): add(chime(79 + k, .25), W + k * .15, .22, (-1) ** k * .3, 'fx')   # LOVE meter filling up
chords = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61], [50, 57, 62, 66]]
for i, ch in enumerate(chords): add(subbass(ch[0] - 12, 1.15, 1.0), W + i * 1.15, .7, 0, 'music'); add(taiko(.6), W + i * 1.15, .4, 0, 'drums'); add(strings(ch, 1.3, 3000), W + i * 1.15, .8, 0, 'pads', .6); add(piano(ch[-1] + 12, 1.1, .8), W + i * 1.15, .55, .2, 'music')
add(choir([62, 66, 69], 5.6), W + .2, .7, 0, 'music', .5)
for m, tt in ((74, 0.0), (76, .55), (78, 1.15), (81, 2.3), (79, 2.85), (78, 3.45), (74, 4.6)): add(piano(m, 1.0, .9), W + tt, .5, -.2, 'music')
Hg = T['hug']
add(whoosh(.5), Hg + .1, .5, .4, 'fx'); add(thud() * .5, Hg + .55, .5, 0, 'fx'); add(chime(91, 1.2), Hg + 1.0, .45, 0, 'fx')
P = T['parade']
for k in range(14): add(pop() * .5, P + .25 + k * .08, .35, (-1) ** k * .5, 'fx')
for k in range(9): add(clap(), P + .6 + k * .17, .55, 0, 'drums', .6)
add(brass([74, 78, 81], .8), P, .5, 0, 'music'); add(choir([66, 69, 74], 2.0), P, .5, 0, 'music', .5)
# ---- 22.2: hair check ----
H = T['hair']
for k, m in enumerate((74, 78, 81, 78, 83, 81)): add(pizz(m, .3), H + .2 + k * .25, 1.0, (-1) ** k * .3, 'music')
add(shutter(), H + 1.05, .9, .3, 'fx')
add(chime(88, 1.5), H + 1.75, .6, .3, 'fx'); add(chime(93, 1.5), H + 1.85, .5, -.3, 'fx')
add(rhodes([50, 57, 62, 66], 3.0), H + .1, 1.1, 0, 'music', .6)
for k in range(6):
    add(kick(.8), H + k * .5, .5, 0, 'drums'); KICKS.append(H + k * .5); add(hat(v=.6), H + k * .5 + .25, .4, .3, 'drums')
    if k % 2: add(clap(), H + k * .5, .45, 0, 'drums', .5)
    if k % 2 == 0: add(eight08(50, .45, 0), H + k * .5, .4, 0, 'music')
# ---- 25.5: booed -> beloved, subscribe ----
Sb = T['sub']
add(impact(1.4), Sb, .8, 0, 'fx'); add(crash(), Sb, .6, 0, 'drums', .5)
trap(Sb, DUR - .2, 140, .9)
add(brass([74, 78, 81], .9), Sb + .05, .55, 0, 'music')
add(bell(93, 1.6), Sb + .55, .7, .3, 'fx'); add(key_click() * 2, Sb + .55, .5, 0, 'fx')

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
