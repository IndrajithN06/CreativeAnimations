#!/usr/bin/env bash
# Episode 18: "The One-Rupee Coin" (Sachin)
set -e
cd "$(dirname "$0")"
SCENE=sachin.html node render.js out/sachin_silent.mp4 30
python3 audio_sachin.py out/sachin_soundtrack.wav
ffmpeg -y -v error -i out/sachin_silent.mp4 -i out/sachin_soundtrack.wav -c:v copy \
  -af "volume=1.15,alimiter=limit=0.89:level=disabled:attack=1:release=60" -c:a aac -b:a 256k -shortest -movflags +faststart out/sachin_one_rupee_coin_noThumb.mp4
# thumbnail as the first 0.4 s, so it can be chosen as the cover from the mobile app
SCENE=sachin.html node thumb.js out/sachin_thumbnail.png
./add_thumb_intro.sh out/sachin_one_rupee_coin_noThumb.mp4 out/sachin_thumbnail.png out/sachin_one_rupee_coin_short.mp4
