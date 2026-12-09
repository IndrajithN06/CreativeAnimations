#!/usr/bin/env bash
# Episode 17: "Rohit Forgets Everything... Except This"
set -e
cd "$(dirname "$0")"
SCENE=rohit.html node render.js out/rohit_silent.mp4 30
python3 audio_rohit.py out/rohit_soundtrack.wav
ffmpeg -y -v error -i out/rohit_silent.mp4 -i out/rohit_soundtrack.wav -c:v copy \
  -af "volume=1.15,alimiter=limit=0.89:level=disabled:attack=1:release=60" -c:a aac -b:a 256k -shortest -movflags +faststart out/rohit_forgets_everything_short.mp4
echo "-> out/rohit_forgets_everything_short.mp4"
