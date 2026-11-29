#!/usr/bin/env bash
# Episode 3: "The Dhoni Review System" -> out/dhoni_review_system_short.mp4
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
SCENE=dhoni.html node render.js out/dhoni_silent.mp4 30
python3 audio_dhoni.py out/dhoni_soundtrack.wav
ffmpeg -y -v error -i out/dhoni_silent.mp4 -i out/dhoni_soundtrack.wav \
  -c:v copy -af alimiter=limit=0.6:level=disabled,volume=0.75 -c:a aac -b:a 192k -shortest -movflags +faststart out/dhoni_review_system_short.mp4
echo "Built out/dhoni_review_system_short.mp4"
