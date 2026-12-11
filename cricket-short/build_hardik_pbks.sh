#!/usr/bin/env bash
# "HARDIK × PUNJAB" — the 2027 trade (35 s). No static cover: frame 1 is already moving and doubles as the thumbnail.
set -e
cd "$(dirname "$0")"
SCENE=hardik_pbks.html node render.js out/hardik_pbks_silent.mp4 30
python3 audio_hardik_pbks.py out/hardik_pbks_soundtrack.wav
ffmpeg -y -v error -i out/hardik_pbks_silent.mp4 -i out/hardik_pbks_soundtrack.wav -c:v copy \
  -af "volume=1.15,alimiter=limit=0.89:level=disabled:attack=1:release=60" -c:a aac -b:a 256k -shortest -movflags +faststart out/hardik_punjab_short.mp4
echo "-> out/hardik_punjab_short.mp4"
