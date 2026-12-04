#!/usr/bin/env bash
# Episode 12: "BOOED -> BELOVED" (Hardik's comeback arc)
set -e
cd "$(dirname "$0")"
SCENE=hardik.html node render.js out/hardik_silent.mp4 30
python3 audio_hardik.py out/hardik_soundtrack.wav
ffmpeg -y -v error -i out/hardik_silent.mp4 -i out/hardik_soundtrack.wav -c:v copy \
  -af "volume=1.15,alimiter=limit=0.89:level=disabled:attack=1:release=60" -c:a aac -b:a 256k -shortest -movflags +faststart out/booed_to_beloved_short.mp4
echo "-> out/booed_to_beloved_short.mp4"
