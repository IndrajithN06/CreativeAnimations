#!/usr/bin/env bash
# Episode 15: "43 WICKETS. STILL DROPPED?" (Mohammed Siraj)
set -e
cd "$(dirname "$0")"
SCENE=siraj.html node render.js out/siraj_silent.mp4 30
python3 audio_siraj.py out/siraj_soundtrack.wav
ffmpeg -y -v error -i out/siraj_silent.mp4 -i out/siraj_soundtrack.wav -c:v copy \
  -af "volume=1.15,alimiter=limit=0.89:level=disabled:attack=1:release=60" -c:a aac -b:a 256k -shortest -movflags +faststart out/siraj_still_dropped_short.mp4
echo "-> out/siraj_still_dropped_short.mp4"
