#!/usr/bin/env bash
# Episode 6: "Travis Headache" -> out/travis_headache_short.mp4
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
SCENE=headache.html node render.js out/headache_silent.mp4 30
python3 audio_headache.py out/headache_soundtrack.wav
ffmpeg -y -v error -i out/headache_silent.mp4 -i out/headache_soundtrack.wav \
  -c:v copy -af alimiter=limit=0.6:level=disabled,volume=0.75 -c:a aac -b:a 192k -shortest -movflags +faststart out/travis_headache_short.mp4
echo "Built out/travis_headache_short.mp4"
