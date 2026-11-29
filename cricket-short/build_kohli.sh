#!/usr/bin/env bash
# Episode 2: "Virat Kohli is very calm" -> out/calm_kohli_short.mp4
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
SCENE=kohli.html node render.js out/kohli_silent.mp4 30
python3 audio_kohli.py out/kohli_soundtrack.wav
ffmpeg -y -v error -i out/kohli_silent.mp4 -i out/kohli_soundtrack.wav \
  -c:v copy -af alimiter=limit=0.6:level=disabled,volume=0.75 -c:a aac -b:a 192k -shortest -movflags +faststart out/calm_kohli_short.mp4
echo "Built out/calm_kohli_short.mp4"
