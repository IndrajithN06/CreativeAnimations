#!/usr/bin/env bash
# Episode 9: "Bowler's Nightmare" -> out/bowlers_nightmare_short.mp4
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
SCENE=nightmare.html node render.js out/nightmare_silent.mp4 30
python3 audio_nightmare.py out/nightmare_soundtrack.wav
ffmpeg -y -v error -i out/nightmare_silent.mp4 -i out/nightmare_soundtrack.wav \
  -c:v copy -af alimiter=limit=0.6:level=disabled,volume=0.75 -c:a aac -b:a 192k -shortest -movflags +faststart out/bowlers_nightmare_short.mp4
echo "Built out/bowlers_nightmare_short.mp4"
