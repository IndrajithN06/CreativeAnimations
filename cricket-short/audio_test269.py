"""Soothing ambient score for episode 8 ("#269", Kohli's Test legacy).
Usage: python3 audio_test269.py out.wav
Original, fully synthesized (no samples): stereo warm pad, felt piano, soft kalimba arps,
vinyl crackle for the scorebook, paper page-turns, and a convolution reverb.
Key: D major (Lydian colour). 72 bpm. Progression Dmaj9 - Bm9 - Gmaj9(#11) - A6sus."""
import sys, wave
import numpy as np

SR, DUR = 44100, 42.6
N = int(SR * DUR)
rng = np.random.default_rng(269)
L = np.zeros(N); Rch = np.zeros(N)
T = dict(open=0, p1=3.4, p2=7.6, p3=11.8, p4=16.0, p5=20.2, p6=24.4, ledger=28.6, walk=33.0, cap=36.8, end=39.6)
BEAT = 60 / 72
BAR = BEAT * 4


def tv(d): return np.arange(int(d * SR)) / SR
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); j = min(N, i + len(sig))
    if i >= N or j <= i: return
    lg, rg = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    L[i:j] += sig[: j - i] * gain * lg * 1.414; Rch[i:j] += sig[: j - i] * gain * rg * 1.414


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR); y = np.empty_like(x); acc = 0.0
    # vectorised one-pole via lfilter-like recursion in chunks
    from itertools import accumulate
    y = np.array(list(accumulate(x * (1 - a), lambda p, v: p * a + v)))
    return y


def env_adsr(d, a, r):
    t = tv(d); return np.minimum(1, t / a) * np.clip((d - t) / r, 0, 1)


# ---------- instruments ----------
def pad(midis, d, bright=1.0):
    """warm detuned pad, slow attack/release, gentle movement"""
    t = tv(d); s = np.zeros(len(t))
    for m in midis:
        f = mtof(m)
        for det in (-0.07, 0.0, 0.07):
            ph = 2 * np.pi * np.cumsum(np.full(len(t), f * 2 ** (det / 12)) * (1 + .002 * np.sin(2 * np.pi * .3 * t))) / SR
            s += np.sin(ph) + .22 * bright * np.sin(2 * ph) + .08 * bright * np.sin(3 * ph)
    s *= (0.85 + 0.15 * np.sin(2 * np.pi * .18 * t))
    return s / (len(midis) * 3) * env_adsr(d, 1.6, 2.2)


def felt_piano(m, d, vel=1.0):
    """soft felt piano: warm partials, muffled attack, long gentle decay"""
    t = tv(d); f = mtof(m); s = np.zeros(len(t))
    for h, amp in ((1, 1), (2, .38), (3, .14), (4, .06), (5, .03)):
        fh = f * h * (1 + .0004 * h * h)
        s += amp * np.sin(2 * np.pi * fh * t) * np.exp(-t * (0.9 + h * 0.8))
    thump = np.sin(2 * np.pi * f * .5 * t) * np.exp(-t * 18) * .25
    return (s + thump) * np.minimum(1, t / .012) * vel * .5


def kalimba(m, d=1.6, vel=1.0):
    t = tv(d); f = mtof(m)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2) + .3 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14)
    return s * np.minimum(1, t / .003) * vel * .32


def sub(m, d):
    t = tv(d); return np.sin(2 * np.pi * mtof(m) * t) * env_adsr(d, .4, 1.2) * .35


def strings(midis, d):
    t = tv(d); s = np.zeros(len(t))
    for i, m in enumerate(midis):
        f = mtof(m); vib = 1 + .003 * np.sin(2 * np.pi * (5 + i * .2) * t) * np.minimum(1, t / 1.5)
        saw = 2 * ((np.cumsum(np.full(len(t), f) * vib) / SR) % 1) - 1
        s += saw
    s = lowpass(s / len(midis), 1800)
    return s * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .8 * .45


def crackle(d, density=9):
    out = np.zeros(int(d * SR)); n = int(d * density)
    for p in rng.integers(0, len(out) - 200, n):
        out[p:p + 60] += rng.standard_normal(60) * np.exp(-np.arange(60) / 8) * rng.uniform(.2, 1)
    hiss = rng.standard_normal(len(out)) * .012
    return out * .18 + hiss


def page_turn():
    t = tv(.55); n = rng.standard_normal(len(t))
    band = lowpass(n, 5000) - lowpass(n, 700)
    env = np.exp(-((t - .18) / .1) ** 2) + .5 * np.exp(-((t - .38) / .06) ** 2)
    return band * env * 1.4


def chime(m, d=3.0):
    t = tv(d); f = mtof(m)
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * dk) for k, a, dk in ((1, 1, 1.1), (2.76, .4, 2.5), (5.4, .2, 4))) * .25


def shaker(d=.12):
    t = tv(d); n = rng.standard_normal(len(t)); hp = n - lowpass(n, 3000)
    return hp * np.exp(-((t - .03) / .025) ** 2) * .25


def swell(d):
    t = tv(d); n = rng.standard_normal(len(t)); b = lowpass(n, 1200) - lowpass(n, 200)
    return b * (t / d) ** 2 * .6


# ---------- harmony ----------
CHORDS = [  # (bass, pad voicing, arp notes)
    (38, [62, 66, 69, 73, 76], [74, 78, 81, 85, 88, 85, 81, 78]),        # Dmaj9
    (35, [59, 62, 66, 69, 73], [71, 74, 78, 81, 85, 81, 78, 74]),        # Bm9
    (31, [59, 62, 66, 69, 73], [67, 71, 74, 78, 81, 78, 74, 73]),        # Gmaj9(#11 colour via C#)
    (33, [57, 61, 64, 66, 71], [69, 73, 76, 78, 83, 78, 76, 73]),        # A6sus2
]
MELODY = [(0, 78, 2), (2, 76, 1), (3, 74, 1), (4, 73, 2), (6, 71, 2),
          (8, 74, 1.5), (9.5, 76, .5), (10, 78, 2), (12, 81, 3), (15, 78, 1)]   # (beat in 4-bar loop, midi, beats)


def section_chords(start, end, arp=True, melody=False, vel=1.0, pad_gain=1.0):
    t0, bar = start, 0
    while t0 < end - .3:
        bass, voicing, arpn = CHORDS[bar % 4]
        d = min(BAR + 2.0, end - t0 + 1.5)
        add(pad(voicing, d), t0, .55 * pad_gain, -.15)
        add(pad([v + 12 for v in voicing[:3]], d, .5), t0, .2 * pad_gain, .25)
        add(sub(bass, min(BAR, end - t0)), t0, .9 * vel)
        add(felt_piano(bass + 12, 3.5, .7 * vel), t0, 1, -.1)
        if arp:
            for k, nn in enumerate(arpn):
                tt = t0 + k * BEAT / 2
                if tt < end - .1: add(kalimba(nn, 1.8, (.75 if k % 2 == 0 else .5) * vel), tt, 1, -.45 + .9 * (k % 4) / 3)
        if melody:
            loop_off = (bar % 4) * 4
            for b, m, ln in MELODY:
                if loop_off <= b < loop_off + 4:
                    tt = t0 + (b - loop_off) * BEAT
                    if tt < end - .2: add(felt_piano(m, ln * BEAT + 2.5, .9 * vel), tt, 1, .12)
        bar += 1; t0 += BAR


# ---------- score ----------
# 0: hook - golden hour, the cap: pad + single piano notes + chime
add(pad([50, 57, 62, 66, 69, 76], T['p1'] + 1.5), 0, .6)
add(sub(38, T['p1']), 0, .7)
for k, m in enumerate((74, 78, 81, 85)): add(felt_piano(m, 3.5, .8), .3 + k * BEAT, 1, -.3 + k * .2)
add(chime(86, 4.0), .9, .7, .2)
add(swell(1.2), T['p1'] - 1.2, .35)

# 1-6: the scorebook chapters: crackle bed, page turns, arps; melody enters at chapter 3
add(crackle(T['ledger'] - T['p1'] + 4), T['p1'], .9)
section_chords(T['p1'], T['p3'], arp=True, melody=False, vel=.85)
section_chords(T['p3'], T['ledger'], arp=True, melody=True, vel=1.0)
for c in (T['p1'], T['p2'], T['p3'], T['p4'], T['p5'], T['p6']):
    add(page_turn(), c - .05, .55, .3)
    add(chime(93 if c != T['p6'] else 90, 2.0), c + .55, .22, -.2)
# light brushed shaker pulse in the middle chapters only
tt = T['p3']
while tt < T['p6']:
    add(shaker(), tt + BEAT / 2, .9, .4); tt += BEAT

# 7: the ledger - beat drops away, strings swell, a gentle tick per stat
add(page_turn(), T['ledger'] - .05, .55, .3)
section_chords(T['ledger'], T['walk'], arp=False, melody=True, vel=.9, pad_gain=1.1)
add(strings([62, 66, 69, 74], T['walk'] - T['ledger'] + 1.5), T['ledger'], .7)
for i in range(4): add(kalimba(86 + [0, 2, 4, 7][i], 2.0, .8), T['ledger'] + .3 + i * .55, 1, -.3 + i * .2)

# 8: walking into the sunset - fullest moment, then thins out
add(strings([50, 57, 62, 66, 69, 74, 78], T['cap'] - T['walk'] + 2.0), T['walk'], .8)
section_chords(T['walk'], T['cap'], arp=True, melody=True, vel=.9)

# 9: "#269, signing off." - resolve on Dmaj9, single notes, long tail
add(pad([50, 57, 62, 66, 69, 73, 76], DUR - T['cap'] + .5), T['cap'], .7)
add(sub(38, DUR - T['cap']), T['cap'], .7)
for k, m in enumerate((81, 78, 74, 73, 74)):
    add(felt_piano(m, 4.0, .85), T['cap'] + .2 + k * BEAT * 1.5, 1, .2 - k * .1)
add(chime(86, 5.0), T['cap'] + .8, .5, -.2)
for k, nn in enumerate((74, 78, 81, 85, 88, 85, 81, 78, 74, 78, 81, 86)):
    tt = T['end'] + k * BEAT / 2
    if tt < DUR - .4: add(kalimba(nn, 1.6, .55), tt, 1, -.4 + .8 * (k % 4) / 3)

# ---------- reverb (stereo convolution with decorrelated exponential-noise IRs) ----------
def ir(seed, rt=2.6):
    r = np.random.default_rng(seed); t = tv(rt)
    x = r.standard_normal(len(t)) * np.exp(-t * 6.9 / rt)
    x = lowpass(x, 6500); x[: int(.012 * SR)] = 0
    return x / np.sqrt((x ** 2).sum())


def convolve(x, h):
    n = len(x) + len(h); nfft = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(h, nfft), nfft)[: len(x)]


wetL = convolve(L, ir(1)); wetR = convolve(Rch, ir(2))
L2 = L * .78 + wetL * .42 + wetR * .08
R2 = Rch * .78 + wetR * .42 + wetL * .08
st = np.stack([L2, R2], 1)
fi, fo = int(.25 * SR), int(1.2 * SR)
st[:fi] *= np.linspace(0, 1, fi)[:, None]; st[-fo:] *= np.linspace(1, 0, fo)[:, None]
st = np.tanh(st * 1.05)
st = st / np.max(np.abs(st)) * 0.8
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print("wrote", sys.argv[1])
