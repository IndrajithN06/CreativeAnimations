#!/usr/bin/env bash
# "The Chase" — Kohli anime edit (15 s)
set -e
cd "$(dirname "$0")"
SCENE=kohli_chase.html node render.js out/kohli_chase_silent.mp4 30
python3 audio_kohli_chase.py out/kohli_chase_soundtrack.wav
ffmpeg -y -v error -i out/kohli_chase_silent.mp4 -i out/kohli_chase_soundtrack.wav -c:v copy \
  -af "volume=1.15,alimiter=limit=0.89:level=disabled:attack=1:release=60" -c:a aac -b:a 256k -shortest -movflags +faststart out/kohli_chase_master_noThumb.mp4
SCENE=kohli_chase.html node thumb.js out/kohli_chase_thumbnail.png
./add_thumb_intro.sh out/kohli_chase_master_noThumb.mp4 out/kohli_chase_thumbnail.png out/kohli_chase_master_short.mp4
