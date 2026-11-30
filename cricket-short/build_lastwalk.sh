#!/usr/bin/env bash
# Episode 7: "The Last Walk" -> out/the_last_walk_short.mp4
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
SCENE=lastwalk.html node render.js out/lastwalk_silent.mp4 30
python3 audio_lastwalk.py out/lastwalk_soundtrack.wav
ffmpeg -y -v error -i out/lastwalk_silent.mp4 -i out/lastwalk_soundtrack.wav \
  -c:v copy -af alimiter=limit=0.6:level=disabled,volume=0.75 -c:a aac -b:a 192k -shortest -movflags +faststart out/the_last_walk_short.mp4
echo "Built out/the_last_walk_short.mp4"
