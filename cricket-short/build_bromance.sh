#!/usr/bin/env bash
# Episode 10: "18 & 17" -> out/kohli_abd_18_17_short.mp4
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
SCENE=bromance.html node render.js out/bromance_silent.mp4 30
python3 audio_1817.py out/bromance_soundtrack.wav
ffmpeg -y -v error -i out/bromance_silent.mp4 -i out/bromance_soundtrack.wav \
  -c:v copy -af alimiter=limit=0.6:level=disabled,volume=0.75 -c:a aac -b:a 192k -shortest -movflags +faststart out/kohli_abd_18_17_short.mp4
echo "Built out/kohli_abd_18_17_short.mp4"
