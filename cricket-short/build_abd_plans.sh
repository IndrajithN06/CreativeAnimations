#!/usr/bin/env bash
# "PLAN A TO PLAN Z" — ABD's 31-ball ODI hundred (30 s). Frame 1 is already moving: the alien craft beams down the #17 jersey.
# Narration: movie-trailer voice (Kokoro TTS, original voice). Set KOKORO_DIR to the folder holding kokoro-v1.0.onnx + voices-v1.0.bin.
set -e
cd "$(dirname "$0")"
[ "$SKIP_RENDER" = 1 ] || SCENE=abd_plan.html node render.js out/abd_plans_silent.mp4 30
python3 audio_abd_plans.py out/abd_plans_soundtrack.wav
python3 vo_abd_plans.py out/abd_vo_raw.wav
# trailer voice: down ~2 semitones (same timing), chest EQ, tight compression, a big hall tail
ffmpeg -y -v error -i out/abd_vo_raw.wav -af "asetrate=24000*0.89,aresample=44100,atempo=1.1236,highpass=f=60,equalizer=f=110:t=q:w=1:g=6,equalizer=f=3000:t=q:w=1.2:g=3,acompressor=threshold=-20dB:ratio=5:attack=5:release=120:makeup=6,aecho=0.85:0.6:70|140:0.22|0.12,volume=1.6" -ac 2 out/abd_vo.wav
# duck the score under the voice, then mix
ffmpeg -y -v error -i out/abd_plans_soundtrack.wav -i out/abd_vo.wav -filter_complex \
  "[1:a]asplit=2[vo][key];[0:a][key]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=250[duck];[duck][vo]amix=inputs=2:normalize=0,volume=1.1,alimiter=limit=0.89:level=disabled:attack=1:release=60[a]" \
  -map "[a]" out/abd_plans_final.wav
ffmpeg -y -v error -i out/abd_plans_silent.mp4 -i out/abd_plans_final.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/abd_plan_a_to_z_short.mp4
echo "-> out/abd_plan_a_to_z_short.mp4"
