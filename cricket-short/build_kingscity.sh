#!/usr/bin/env bash
# Episode 11: "King's City 18" -> out/kings_city_18_short.mp4
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
SCENE=kingscity.html node render.js out/kingscity_silent.mp4 30
python3 audio_kingscity.py out/kingscity_soundtrack.wav
ffmpeg -y -v error -i out/kingscity_silent.mp4 -i out/kingscity_soundtrack.wav \
  -c:v copy -af alimiter=limit=0.89:level=disabled:attack=1:release=60 -c:a aac -b:a 256k -shortest -movflags +faststart out/kings_city_18_short.mp4
echo "Built out/kings_city_18_short.mp4"
