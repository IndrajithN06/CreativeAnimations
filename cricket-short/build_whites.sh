#!/usr/bin/env bash
# Episode 13: "WHITES. A MEMORY." (Kohli's Test era as an emotional, aggressive flashback)
set -e
cd "$(dirname "$0")"
SCENE=whites.html node render.js out/whites_silent.mp4 30
python3 audio_whites.py out/whites_soundtrack.wav
ffmpeg -y -v error -i out/whites_silent.mp4 -i out/whites_soundtrack.wav -c:v copy \
  -af "volume=1.15,alimiter=limit=0.89:level=disabled:attack=1:release=60" -c:a aac -b:a 256k -shortest -movflags +faststart out/whites_a_memory_short.mp4
echo "-> out/whites_a_memory_short.mp4"
