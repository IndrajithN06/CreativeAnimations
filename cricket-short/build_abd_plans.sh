#!/usr/bin/env bash
# "PLAN A TO PLAN Z" — ABD's 31-ball ODI hundred (30 s). Frame 1 is already moving: the alien craft beams down the #17 jersey.
# No narration by default (NARRATION=1 adds the Gen-Z voice) (Kokoro TTS, original voice). Set KOKORO_DIR to the folder holding kokoro-v1.0.onnx + voices-v1.0.bin.
set -e
cd "$(dirname "$0")"
[ "$SKIP_RENDER" = 1 ] || SCENE=abd_plan.html node render.js out/abd_plans_silent.mp4 30
python3 audio_abd_plans.py out/abd_plans_soundtrack.wav
if [ "$NARRATION" = 1 ]; then   # optional Gen-Z voice (off by default)
python3 vo_abd_plans.py out/abd_vo_raw.wav
ffmpeg -y -v error -i out/abd_vo_raw.wav -af "aresample=44100,highpass=f=80,equalizer=f=200:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.2:g=4,acompressor=threshold=-20dB:ratio=4:attack=5:release=100:makeup=6,aecho=0.8:0.4:25:0.12,volume=1.7" -ac 2 out/abd_vo.wav
ffmpeg -y -v error -i out/abd_plans_soundtrack.wav -i out/abd_vo.wav -filter_complex \
  "[1:a]asplit=2[vo][key];[0:a][key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=250[duck];[duck][vo]amix=inputs=2:normalize=0,volume=1.1,alimiter=limit=0.89:level=disabled:attack=1:release=60[a]" \
  -map "[a]" out/abd_plans_final.wav
else
ffmpeg -y -v error -i out/abd_plans_soundtrack.wav -af "volume=1.15,alimiter=limit=0.89:level=disabled:attack=1:release=60" out/abd_plans_final.wav
fi
ffmpeg -y -v error -i out/abd_plans_silent.mp4 -i out/abd_plans_final.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/abd_plan_a_to_z_short.mp4
echo "-> out/abd_plan_a_to_z_short.mp4"
