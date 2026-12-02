"""Premium score for episode 10 ("18 & 17"). Original and fully synthesized, stereo.
Usage: python3 audio_1817.py out.wav

One theme (D major) told through the story:
  hook   : cinematic: felt piano + string swell + choir, heartbeat taiko, riser into the freeze, tape rewind
  2016   : modern anthem groove (128 bpm): punchy kick, layered claps, 16th hats, sidechained supersaw chords,
           pluck arpeggio, sub bass, the theme on a warm synth lead; impacts on every shot; snare build into a drop
  comedy : playful pizzicato chase (164 bpm) with bouncy bass, slide whistle, crash when the hat lands
  2021   : the theme on solo felt piano in B minor, cello pad, rain, long hall reverb, a breath of silence
  2025   : reverse swell into a huge impact; strings + brass + choir carry the theme over taiko,
           then the full groove drops back in for the trophy lift; claps for the chant; a stop for the facepalm
  end    : anthem reprise, riser into the third glove, impact, the bell
Mix: buses (drums / music / sidechained pads / fx), two convolution reverbs, pump sidechain, glue compressor,
gentle air shelf, soft clip.
"""
import sys, wave
import numpy as np

SR, DUR = 44100, 48.0
N = int(SR * DUR)
rng = np.random.default_rng(1817)
T = dict(hook=0, y11=3.0, y16=6.2, walk=7.1, bump=7.8, helmet=8.4, split=10.0, board=15.3, cel=16.6, run=18.3, y21=22.3, y25=31.3, end=41.7)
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

# ============================ SCORE ============================
# ---- hook: cinematic swell, heartbeat, riser into the freeze, rewind ----
add(strings([50, 57, 62, 66, 69], 2.8), 0, .9, 0, 'music', .6)
add(choir([62, 66, 69, 74], 2.6), .05, .8, 0, 'music', .5)
for k, (m, ln) in enumerate(((78, .5), (76, .25), (78, .25), (81, 1.0))):
    add(piano(m, 2.4, .9), [.15, .7, .95, 1.2][k], 1, .15, 'music')
add(piano(50, 2.6, .7), .15, 1, -.2, 'music'); add(piano(57, 2.4, .5), .15, 1, -.1, 'music')
for k in range(3): add(heartbeat(), .1 + k * .7, .8, 0, 'drums')
add(crowd(2.4), 0, .25, 0, 'fx')
for fw in (.2, .7, 1.3): add(firework(), fw, .35, -.5 + fw * .6, 'fx')
add(riser(1.0, .9), 1.3, .8, 0, 'fx')
add(tape_rewind(.55), 2.45, .75, 0, 'fx')

# ---- 2011: the first hello: warm, gentle; a soft lift when the gloves meet ----
Y11 = T['y11']
for k, m in enumerate((88, 88, 93)): add(blip(m), Y11 + .05 + k * .14, .45, .2, 'fx')
add(strings([50, 57, 62, 66], T['y16'] - Y11 - .3), Y11 + .3, .55, 0, 'music', .5)
b = 60 / 92
for k, (m, ln) in enumerate(((78, 1), (76, .5), (78, .5), (81, 1.5), (79, .5), (78, 1))):
    add(piano(m, 2.2, .75), Y11 + .65 + sum(x[1] for x in ((78, 1), (76, .5), (78, .5), (81, 1.5), (79, .5), (78, 1))[:k]) * b, 1, .15, 'music')
add(pizz(62, .3), Y11 + 2.0, .5, -.3, 'music'); add(pizz(66, .3), Y11 + 2.2, .5, .3, 'music')        # the "?" moment
for k, m in enumerate((74, 78, 81, 86)): add(pluck(m, .5), Y11 + 2.75 + k * .05, .55, -.3 + .2 * k, 'music')
add(impact(.8) * .4, Y11 + 2.75, .6, 0, 'fx')

# ---- 2016: date flicker, filtered intro opening up, bump impact, full groove ----
for k, m in enumerate((88, 88, 93)): add(blip(m), T['y16'] + .05 + k * .14, .5, .2, 'fx')
add(piano(74, 1.2, .5), T['y16'] + .4, 1, 0, 'music')
groove(T['walk'] - .4, T['split'], 128, .9, False, False, .35)       # filtered intro under the walk-out
add(riser(T['bump'] + .3 - T['walk'], .8), T['walk'], .7, 0, 'fx')
add(impact(1.8), T['bump'] + .3, .9, 0, 'fx'); add(crash(), T['bump'] + .3, .6, 0, 'drums', .5)
add(clonk(), T['helmet'] + .4, .9, 0, 'fx'); add(crash(1.0) * .4, T['helmet'] + .4, .5, 0, 'drums')
for k in range(3): add(bell(96 + k * 2, .5) * .5, T['helmet'] + .5 + k * .12, .4, -.4 + .4 * k, 'fx')
add(boing(), T['helmet'] + 1.1, .9, 0, 'fx')
groove(T['split'], T['board'] - .45, 128, 1.0, True, True, 1.0)
cyc = (T['board'] - T['split']) / 4
for k in range(4):                                                   # an accent on every shot
    tc = T['split'] + k * cyc + cyc * .55
    add(impact(.6) * .45, tc, .6, -.3 if k % 2 == 0 else .3, 'fx'); add(whoosh(.3), tc - .25, .4, 0, 'fx')
for k in range(8): add(snare(), T['board'] - .45 + k * .45 / 8, .25 + k * .06, 0, 'drums')   # snare build
add(riser(.9, 1.0), T['board'] - .9, .6, 0, 'fx')
# drop: the celebration
groove(T['board'], T['run'] - .1, 128, 1.0, True, True, 1.0, 1.15)
add(impact(2.0), T['board'], .9, 0, 'fx'); add(crash(), T['board'], .8, 0, 'drums', .5)
add(impact(.6) * .6, T['board'] + .35, .8, .3, 'fx'); add(clonk() * .6, T['board'] + .35, .5, .3, 'fx')     # ball hits the scoreboard
add(slide_whistle(.6), T['board'] + .4, .5, 0, 'fx')                                                   # the 9 falls
add(bell(91, 1.5), T['board'] + 1.0, .6, -.2, 'fx')                                                    # caught!
add(crash(), T['cel'], .6, 0, 'drums', .5)
add(choir([62, 66, 69, 74], 2.5), T['cel'], .7, 0, 'music', .5)
add(crowd(3.0), T['cel'], .45, 0, 'fx')

# ---- comedy: pizzicato chase ----
R = T['run']; pb = 60 / 164
add(slide_whistle(.35, True), R + .45, .6, 0, 'fx')
melp = [74, 78, 81, 78, 76, 79, 83, 79, 74, 78, 81, 86, 85, 81, 76, 73]
t0, k = R + .9, 0
while t0 < T['y21'] - .35:
    add(pizz(melp[k % 16]), t0, .9, .3, 'music'); add(pizz(melp[k % 16] - 24, .25), t0, .7, -.3, 'music')
    if k % 2 == 0: add(kick(.7), t0, .6, 0, 'drums'); KICKS.append(t0)
    else: add(clap(), t0, .32, 0, 'drums')
    add(hat(v=.6), t0 + pb / 2, .3, .4, 'drums')
    t0 += pb; k += 1
for k in range(3): add(whoosh(.35), R + .9 + k * .5, .7, -.7 + k * .7, 'fx')
add(crash(), R + 2.9, .9, 0, 'drums', .5)
add(slide_whistle(.5), T['y21'] - .6, .4, 0, 'fx')

# ---- 2021: solo piano in B minor, rain, a breath of air ----
Y21 = T['y21']
add(lp(rain(T['y25'] - Y21 + 1.0), 6000), Y21, .2, 0, 'fx')
add(strings([35, 47, 54], T['y25'] - Y21, 900), Y21 + .2, .55, 0, 'music', .5)
b = 60 / 64; t0 = Y21 + .5
MEL_MIN = [(0, 74, 1), (1, 73, 1), (2, 71, 2), (4, 69, 1), (5, 71, 1), (6, 66, 2), (8, 67, 1), (9, 69, 1), (10, 71, 2), (12, 69, 1), (13, 66, 3)]
for bt, m, ln in MEL_MIN: add(piano(m, ln * b + 2.0, 1.0), t0 + bt * b, 1.2, .1, 'music')
for k, (r, ch) in enumerate(((47, [59, 62, 66]), (43, [55, 59, 62]), (38, [57, 62, 66]), (45, [57, 61, 64]))):
    add(piano(r, 4 * b + 1.5, .55), t0 + k * 4 * b, 1, -.25, 'music')
    for i, m in enumerate(ch): add(piano(m, 4 * b + 1, .35), t0 + k * 4 * b + .02 * i + b, 1, -.1, 'music')

add(slide_whistle(.35, True) * .6, Y21 + 1.45, .5, 0, 'fx')            # "YES!" sprint
add(lp(noise(.5), 600) * np.exp(-tv(.5) * 6) * 2.2, Y21 + 2.45, .7, .3, 'fx')   # the dive / slide
add(lp(crowd(1.2), 1500) * .4, Y21 + 1.8, .4, 0, 'fx')                 # crowd that falls silent

# ---- 2025: reverse swell, the theme on orchestra, the drop for the trophy lift ----
Y = T['y25']
add(reverse_swell(.9), Y - .1, .9, 0, 'fx')
add(impact(2.6), Y + .8, 1.0, 0, 'fx'); add(crash(3.0), Y + .8, .8, 0, 'drums', .6)
add(choir([62, 66, 69, 74, 78], 3.0), Y + .8, .9, 0, 'music', .6)
b = 60 / 96; t0 = Y + .9
for bt, m, ln in MEL[:9]:
    add(brass([m, m - 12], ln * b * .97), t0 + bt * b, .55, .1, 'music')
    add(strings([m, m + 12], ln * b + .25), t0 + bt * b, .55, -.1, 'music', .5)
for k in range(2):
    ch = PROG[k]
    add(strings([c - 12 for c in ch] + [ch[2]], 4 * b + .4), t0 + k * 4 * b, .8, 0, 'music', .6)
    add(choir(ch[1:], 4 * b), t0 + k * 4 * b, .6, 0, 'music', .4)
    for i in range(4): add(taiko(.7 if i == 0 else .4), t0 + k * 4 * b + i * b, .7, -.2 + .1 * i, 'drums')
add(crowd(9.5), Y + 1.0, .4, 0, 'fx')
add(slide_whistle(.4), Y + 1.33, .55, .3, 'fx'); add(kick(.6), Y + 1.4, .5, .3, 'drums')            # AB trips on the rope
add(splash(), Y + 3.1, .8, -.3, 'fx'); add(slide_whistle(.6, True), Y + 3.1, .6, -.3, 'fx')        # the umpire slips
add(kick(.7), Y + 3.95, .6, -.2, 'drums')
for fw in (1.0, 1.4, 2.0, 2.6, 3.2, 4.4, 5.4, 6.4): add(firework(), Y + fw, .35, -.6 + (fw % 1.2), 'fx')
add(riser(.9, .9), Y + 4.3, .6, 0, 'fx')
groove(Y + 5.2, Y + 6.75, 128, 1.0, True, True, 1.0, 1.1)              # the trophy lift: everything at once
add(impact(1.8), Y + 5.2, .85, 0, 'fx'); add(crash(), Y + 5.2, .8, 0, 'drums', .5)
add(strings([62, 69, 74, 78], 1.6), Y + 5.2, .6, 0, 'music', .6)
# the chant: stadium claps on the beat, ABD's clap a beat behind; the groove keeps going, lighter
groove(Y + 6.8, Y + 8.8, 128, .55, False, True, .7)
for k in range(4):
    add(clap(), Y + 6.8 + k * .5, 1.0, -.25, 'drums', .5); add(crowd(.22) * 1.6, Y + 6.8 + k * .5, .45, 0, 'fx')
    add(clap(), Y + 7.02 + k * .5, .75, .45, 'drums')
add(slide_whistle(.5), Y + 8.8, .5, 0, 'fx')                          # facepalm: everything stops
for k, m in enumerate((74, 73, 72)): add(pizz(m - 12, .35), Y + 8.85 + k * .18, .7, 0, 'music')
add(tom(50), Y + 9.25, .7, -.3, 'drums'); add(tom(45), Y + 9.35, .7, .3, 'drums')   # fill back into the laugh
groove(Y + 9.4, T['end'] - .05, 128, .8, False, True, .9)

# ---- end: anthem reprise, riser into the third glove, impact, the bell ----
E = T['end']
groove(E, E + 3.55, 128, .95, True, True, 1.0)
for k, m in enumerate((86, 90, 93)): add(bell(m, 1.5) * .5, E + 1.1 + k * .08, .5, -.3 + .3 * k, 'fx')   # the shadows' bump
add(riser(.8, 1.0), E + 2.8, .7, 0, 'fx')
for k in range(6): add(snare(), E + 3.25 + k * .05, .3 + k * .07, 0, 'drums')
add(impact(2.8), E + 3.6, 1.0, 0, 'fx'); add(crash(3.0), E + 3.6, .8, 0, 'drums', .6)
add(supersaw([62, 66, 69, 74, 78], 3.0, 3000), E + 3.6, .7, 0, 'music', .8)
add(choir([62, 66, 69, 74], 3.0), E + 3.6, .8, 0, 'music', .5)
add(strings([50, 62, 69, 74, 78], 3.0), E + 3.6, .7, 0, 'music', .5)
add(subbass(38, 3.0), E + 3.6, .45, 0, 'music')
add(blip(88, .05), E + 4.5, .4, .3, 'fx')                               # the button press
add(bell(91, 2.0), E + 4.7, .7, .3, 'fx'); add(bell(86, 2.0), E + 4.85, .5, -.2, 'fx')
for k, m in enumerate((74, 78, 81, 86)): add(piano(m, 1.8, .7), E + 4.8 + k * .14, 1, -.3 + .2 * k, 'music')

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
thr = np.percentile(lvl, 70)
gain = np.where(lvl > thr, (lvl / thr) ** (1 / 3 - 1), 1.0)
gain = smooth(gain, .01 * SR)[:N]
mix *= gain[:, None]
mix = mix + .18 * np.stack([hp(mix[:, 0], 7000), hp(mix[:, 1], 7000)], 1)       # air shelf
fi, fo = int(.02 * SR), int(.5 * SR)
mix[:fi] *= np.linspace(0, 1, fi)[:, None]; mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = np.tanh(mix / np.max(np.abs(mix)) * 1.6) / np.tanh(1.6)
mix = mix / np.max(np.abs(mix)) * .89
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("wrote", sys.argv[1])
