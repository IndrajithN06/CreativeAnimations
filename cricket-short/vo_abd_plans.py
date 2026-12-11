"""Movie-trailer narration for "PLAN A TO PLAN Z" (an original deep voice from the open Kokoro TTS model, no real person
imitated). Writes a raw 24 kHz VO track; build_abd_plans.sh pitches it down, adds trailer EQ/reverb and ducks the music.
Usage: KOKORO_DIR=/path/with/model python3 vo_abd_plans.py out.wav"""
import os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.environ.get('KOKORO_DIR', '.')
k = Kokoro(os.path.join(D, 'kokoro-v1.0.onnx'), os.path.join(D, 'voices-v1.0.bin'))
VOICE, SR, DUR = 'am_onyx', 24000, 30.0
LINES = [   # (start s, text, speed) — timed to the cuts
    (0.1, 'In a world... where no plan works...', .95),
    (2.45, 'One team. Twenty-six plans.', .9),
    (8.15, 'Zero answers.', .85),
    (11.1, 'Pure... panic.', .85),
    (14.25, 'Thirty-one balls.', .82),
    (17.45, 'One hundred runs.', .85),
    (26.75, 'Alien... or Mister three-sixty?', .9)]
out = np.zeros(int(DUR * SR) + SR)
end = 0
for at, text, sp in LINES:
    a, sr = k.create(text, voice=VOICE, speed=sp, lang='en-us'); assert sr == SR
    nz = np.nonzero(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 240): nz[-1] + 2400]   # trim silences
    i = int(at * SR); assert i >= end, f'overlap at {at}'
    out[i:i + len(a)] += a; end = i + len(a)
    print(f'{at:5.2f}-{end / SR:5.2f}  {text}')
sf.write(sys.argv[1], out[: int(DUR * SR)].astype(np.float32), SR)
