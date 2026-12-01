"""Score for episode 9 ("Bowler's Nightmare"): a boss-rush with a theme per boss.
Usage: python3 audio_nightmare.py out.wav
Original and fully synthesized (no samples), stereo with convolution reverb.
  Menu / end card  : chiptune (square waves, noise drums), C minor, 150 bpm
  Level 1  Gayle   : reggae one-drop: organ skank, deep bass, steel pan, G minor, 84 bpm
  Level 2  ABD     : swung jazz-funk: FM electric piano, walking bass, brushes, F major, 104 bpm
  Final    Kohli   : epic: taiko, brass stabs, choir pad, shepard riser, D minor, 120 bpm
  Bonus level      : chiptune stings, tense taiko, Bunty runs away
"""
import sys, wave
import numpy as np

SR, DUR = 44100, 38.0
N = int(SR * DUR)
rng = np.random.default_rng(9)
L = np.zeros(N); R = np.zeros(N)
T = dict(open=0, c1=3.2, gayle=4.6, c2=11.2, abd=12.6, c3=19.6, kohli=21.2, bonus=29.0, end=34.6)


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


# =============================== SCORE ===============================
# ---- MENU THEME (chiptune, 150 bpm, C minor) ----
MENU_MEL = [72, 75, 79, 75, 77, 80, 84, 80, 79, 75, 72, 75, 74, 77, 79, 83]
MENU_BASS = [48, 48, 44, 44, 41, 41, 43, 43]
def menu_theme(start, end, vol=1.0, bright=1.0):
    b = 60 / 150 / 2; t0, i = start, 0
    while t0 < end - .05:
        add(square(MENU_MEL[i % 16] + (12 if bright > 1 and i % 4 == 0 else 0), b * .95, .25, .16 * vol), t0, 1, .2)
        add(square(MENU_BASS[(i // 4) % 8], b * .9, .5, .14 * vol), t0, 1, -.2)
        add(noisedrum('k' if i % 4 == 0 else 's' if i % 4 == 2 else 'h'), t0, .7 * vol)
        i += 1; t0 += b
menu_theme(0.0, T['c1'] - .05)
add(gliss(1800, 200, .5), 2.0, .8)                 # "ALL THREE?!"
add(boom(1.0), 2.0, .8)
add(heartbeat(), 2.5, .6)

# ---- level cards ----
def fight_card(t0, final=False):
    add(whoosh(.4), t0 - .1, .7, -.4)
    if final:
        add(brass([50, 53, 57], 1.2, .7), t0 + .45, .9); add(taiko(1.2), t0 + .45, 1.0); add(boom(1.6), t0 + .45, .7)
        add(choir([62, 65, 69], 1.2), t0 + .45, 1.0)
    else:
        add(brass([60, 64, 67, 72], .6), t0 + .45, .9); add(kick(1.2), t0 + .45, 1.0); add(boom(.8), t0 + .45, .5)
        add(gliss(400, 1600, .25), t0 + .2, .4)
fight_card(T['c1']); fight_card(T['c2']); fight_card(T['c3'], True)

# ---- LEVEL 1: GAYLE (reggae one-drop, 84 bpm, G minor) ----
G = T['gayle']; GB = 60 / 84
G_CH = [[55, 58, 62], [60, 63, 67], [55, 58, 62], [62, 66, 69]]       # Gm  Cm  Gm  D
G_BASS = [[43, 0, 46, 0, 43, 0, 50, 48], [48, 0, 51, 0, 48, 0, 55, 51], [43, 0, 46, 0, 43, 0, 50, 48], [50, 0, 54, 0, 57, 0, 54, 50]]
PAN = [79, 77, 74, 70, 74, 77, 79, 82, 81, 79, 74, 70]
def reggae(start, end, vol=1.0, melody=True):
    t0, beat = start, 0
    while t0 < end - .05:
        bar, b = beat // 4, beat % 4
        if b == 2: add(kick(), t0, .8 * vol); add(rim(), t0, .5 * vol, .2)
        add(hat(), t0, .25 * vol, .4); add(hat(), t0 + GB / 2, .18 * vol, .4)
        add(organ(G_CH[bar % 4], GB * .28), t0 + GB / 2, .9 * vol, -.3)              # the skank on the off-beat
        for k in range(2):
            m = G_BASS[bar % 4][b * 2 + k]
            if m: add(bass(m - 12, GB * .48, 1.5), t0 + k * GB / 2, .9 * vol)
        if melody and b in (0, 1, 3): add(steelpan(PAN[(beat * 7 // 4) % 12], 1.0), t0 + (GB / 2 if b == 3 else 0), .9 * vol, .35)
        beat += 1; t0 += GB
def footsteps(t0, t1, gap=.19, g=.5):
    t = t0; k = 0
    while t < t1: add(thud() * .5, t, g * (.6 + .4 * (t - t0) / max(.01, t1 - t0)), -.15 if k % 2 else .15); t += gap * (1 - .25 * (t - t0) / max(.01, t1 - t0)); k += 1
def pitch_bounce():
    a = thud() * .3; c = clack() * 1.2; a[:len(c)] += c; return a
def scoop_tick():
    t = tv(.25); return np.sin(2 * np.pi * 1300 * t) * np.exp(-t * 40) * .6 + noise(.25) * np.exp(-t * 70) * .5
def rise(d):
    t = tv(d); n = noise(d); b = smooth(n, 5) - smooth(n, 40); return b * (t / d) ** 1.5 * 2.4
add(slurp_yawn(), G + .05, .8)
reggae(G, G + 2.05, .85)
footsteps(G + .1, G + .7, .16)
add(thud(), G + .95, .6); add(thud(), G + 1.15, .8)            # Bumrah's hop + front-foot landing
add(pitch_bounce(), G + 1.3 + .7 * .72, .8, .1)
add(crack(), G + 2.0, 1.2); add(boom(.8), G + 2.0, .5)
add(rise(.75), G + 2.05, .9); add(crowd(1.6), G + 2.05, .6)                     # camera tilts up after the six
add(brass([67, 71, 74], .5), G + 2.15, .7)
add(pad([55, 62, 70], 1.0), G + 2.8, .7)                                           # space
add(gliss(200, 2400, .45, 'sine'), G + 2.8, .5)
add(bonk(), G + 3.25, .9); add(stamp(), G + 3.25, .6)
reggae(G + 3.7, T['c2'] - .05, 1.0)
add(pop(), G + 4.3, .5)

# ---- LEVEL 2: ABD (swung jazz-funk, 104 bpm, F major) ----
A = T['abd']; AB = 60 / 104; SW = .64
A_CH = [[53, 57, 60, 64], [50, 53, 57, 60], [55, 58, 62, 65], [48, 52, 55, 58, 62]]   # Fmaj7 Dm7 Gm7 C9
A_WALK = [[41, 45, 48, 52], [38, 41, 45, 48], [43, 46, 50, 52], [36, 40, 43, 46]]
def jazz(start, end, vol=1.0):
    t0, beat = start, 0
    while t0 < end - .05:
        bar, b = beat // 4, beat % 4
        add(ride(), t0, .35 * vol, .45); add(ride(), t0 + AB * SW, .2 * vol, .45)
        if b in (1, 3): add(brush(), t0, .7 * vol, -.2)
        if b == 0: add(kick(.7), t0, .6 * vol)
        add(bass(A_WALK[bar % 4][b] - 12, AB * .9, .4), t0, .9 * vol)
        if b in (0, 2):
            for k, m in enumerate(A_CH[bar % 4]): add(rhodes(m, AB * 1.6), t0 + AB * (SW if b == 2 else 0) + k * .012, .55 * vol, -.35 + k * .2)
        beat += 1; t0 += AB
jazz(A, T['c3'] - .05, 1.0)
footsteps(A + .1, A + .6, .16, .45)
add(thud(), A + .85, .6); add(thud(), A + 1.05, .8)
add(pitch_bounce(), A + 1.2 + .75 * .72, .8, .1)
add(gliss(600, 250, .35, 'sine'), A + 1.4, .35)                                    # drops to one knee
add(scoop_tick(), A + 1.95, 1.0)
add(rise(1.2), A + 2.0, .8, .3); add(crowd(1.5), A + 2.2, .55)
add(pop(), A + 3.5, .5)
add(badumtss(), A + 4.7, .9)                                                       # "It is now."

# ---- FINAL BOSS: KOHLI (epic, D minor) ----
K = T['kohli']
add(taiko(1.4), K, 1.0); add(brass([38, 45, 50], 1.0, .6), K, .9); add(choir([50, 57, 62], 1.0), K, .9)
add(shepard(1.5), K + .9, .8)                                         # dolly-zoom riser
for k in range(4): add(heartbeat(), K + .9 + k * .38, .7)
for k in range(9): add(clack(), K + 1.0 + k * .15, .6, -.3 if k % 2 else .3)   # knees knocking
footsteps(K + 2.45, K + 2.7, .16, .45)
add(thud(), K + 2.95, .6); add(thud(), K + 3.15, .8)
rv = whoosh(1.0)[::-1]; add(rv, K + 3.3, .7)                          # slow-mo full toss
add(gliss(300, 180, 1.0, 'sine'), K + 3.3, .35)
for k in range(5): add(heartbeat() * .5, K + 3.35 + k * .2, .45)
add(gliss(500, 120, .35, 'sine'), K + 3.95, .4)                                  # cut into slow-mo
add(whoosh(.35), K + 4.0, .6, -.3)                                                  # the downswing
add(crack(), K + 4.3, 1.3); add(boom(1.4), K + 4.3, .9)                            # anime impact
add(sum(np.sin(2 * np.pi * f_ * tv(1.2)) * np.exp(-tv(1.2) * k_) for f_, k_ in ((1318.5, 3), (1760, 3.5), (2637, 4.5), (3520, 5))) * .12, K + 4.67, 1.0)   # freeze sparkle
add(brass([62, 66, 69, 74], .8), K + 4.67, .7)
n = noise(1.05); roll = (smooth(n, 30) - smooth(n, 200)) * 3 * np.linspace(.6, 1, len(n))   # ball racing over the grass
add(roll, K + 4.95, .6, -.3); add(crowd(2.2), K + 4.95, .65)
add(whoosh(.4), K + 5.2, .5, .5); add(thud(), K + 5.35, .5)                        # fielder dives
add(pop(), K + 5.8, .6)
for k in range(6):                                                    # taiko + brass battle hits (Kohli roars)
    tt = K + 5.95 + k * .22
    add(taiko(.9 if k % 2 == 0 else .6), tt, .9, -.3 if k % 2 else .3)
    if k % 2 == 0: add(brass([50, 53, 57, 62], .35), tt, .7)
add(choir([50, 57, 62, 65], .7), K + 5.95, 1.0)
GO = K + 6.6                                                          # GAME OVER jingle (chiptune, descending)
for k, m in enumerate((72, 71, 70, 69, 67, 64, 60)):
    add(square(m, .14 if k < 6 else .4, .5, .22), GO + .05 + k * .12, 1)

# ---- BONUS LEVEL ----
B = T['bonus']
add(blip(72, .08), B + .05, .5); add(blip(76, .08), B + .5, .5); add(blip(84, .14), B + .58, .5)   # CONTINUE? -> YES
for k, m in enumerate((60, 64, 67, 72, 76, 79, 84)): add(square(m, .1, .25, .2), B + .9 + k * .07, 1, -.3 + k * .1)
add(boom(1.0), B + 1.0, .7); add(brass([60, 64, 67, 72], .5), B + 1.0, .7)
add(pad([48, 51, 55], 1.4), B + 2.1, .6)
for k in range(3): add(taiko(.6), B + 2.15 + k * .38, .7)
add(clack() * 1.5, B + 3.3, .9); add(clack(), B + 3.5, .5)                          # the ball drops
add(brass([49, 52, 55], .4), B + 3.6, .8); add(gliss(1600, 300, .3), B + 3.6, .5)  # "!!!"
footsteps(B + 3.8, B + 4.5, .1, .7)
add(whoosh(.6), B + 4.0, .9, .4)
for k, m in enumerate((72, 67, 64, 60, 55)): add(blip(m, .1, .5), B + 4.6 + k * .1, .5)   # "left the game"

# ---- END CARD: menu theme reprise, brighter ----
menu_theme(T['end'], DUR - .3, .9, 1.3)
for k in range(3): add(pop(), T['end'] + .2 + k * .15, .4)

# =============================== MIX ===============================
def ir(seed, rt=1.6):
    r = np.random.default_rng(seed); t = tv(rt)
    x = r.standard_normal(len(t)) * np.exp(-t * 6.9 / rt); x = lp(x, 7000)[: len(t)]; x[: int(.01 * SR)] = 0
    return x / np.sqrt((x ** 2).sum())
def conv(x, h):
    n = len(x) + len(h); nf = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(h, nf), nf)[: len(x)]
wl, wr = conv(L, ir(1)), conv(R, ir(2))
st = np.stack([L * .85 + wl * .28 + wr * .05, R * .85 + wr * .28 + wl * .05], 1)
fo = int(.4 * SR); st[-fo:] *= np.linspace(1, 0, fo)[:, None]
st = np.tanh(st * 1.1); st = st / np.max(np.abs(st)) * .8
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print("wrote", sys.argv[1])
