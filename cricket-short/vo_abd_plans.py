"""Gen-Z deadpan narration for "PLAN A TO PLAN Z" (an original deep voice from the open Kokoro TTS model, no real person
imitated). Writes a raw 24 kHz VO track; build_abd_plans.sh adds a light EQ/room and ducks the music.
Usage: KOKORO_DIR=/path/with/model python3 vo_abd_plans.py out.wav"""
import os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = os.environ.get('KOKORO_DIR', '.')
k = Kokoro(os.path.join(D, 'kokoro-v1.0.onnx'), os.path.join(D, 'voices-v1.0.bin'))
VOICE, SR, DUR = 'am_puck', 24000, 30.0
LINES = [   # (start s, text, speed) — Gen-Z deadpan, timed to the cuts
    (0.1, 'Bro got beamed down.', 1.0),
    (2.45, 'Team meeting. Twenty-six plans. Easy.', 1.05),
    (5.6, 'Plan A? Cooked.', 1.0),
    (8.15, 'Plan B? Also cooked.', 1.0),
    (10.5, "Fifty in sixteen. He's speedrunning.", 1.1),
    (12.65, "Crowd's catching more than the fielders.", 1.2),
    (14.4, 'Ball thirty-one. No pressure.', 1.0),
    (17.5, 'Hundred. In thirty-one. Unreal.', 1.0),
    (19.8, 'Plan Z: just vibe.', 1.0),
    (21.5, 'Main character energy.', 1.0),
    (23.2, 'No cap, these stats are real.', 1.0),
    (26.8, 'Alien or Mister three-sixty? Chat, decide.', 1.0)]
out = np.zeros(int(DUR * SR) + SR)
end = 0
for at, text, sp in LINES:
    a, sr = k.create(text, voice=VOICE, speed=sp, lang='en-us'); assert sr == SR
    nz = np.nonzero(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 240): nz[-1] + 2400]   # trim silences
    i = int(at * SR); assert i >= end, f'overlap at {at}'
    out[i:i + len(a)] += a; end = i + len(a)
    print(f'{at:5.2f}-{end / SR:5.2f}  {text}')
sf.write(sys.argv[1], out[: int(DUR * SR)].astype(np.float32), SR)
