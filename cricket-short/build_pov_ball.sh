#!/usr/bin/env bash
# "POV: You're the Ball" — Kohli (19 s, 11-scene spec)
set -e
cd "$(dirname "$0")"
SCENE=pov_ball.html node render.js out/pov_ball_silent.mp4 30
python3 audio_pov_ball.py out/pov_ball_soundtrack.wav
ffmpeg -y -v error -i out/pov_ball_silent.mp4 -i out/pov_ball_soundtrack.wav -c:v copy \
  -af "volume=1.15,alimiter=limit=0.89:level=disabled:attack=1:release=60" -c:a aac -b:a 256k -shortest -movflags +faststart out/pov_ball_kohli_noThumb.mp4
SCENE=pov_ball.html node thumb.js out/pov_ball_thumbnail.png
./add_thumb_intro.sh out/pov_ball_kohli_noThumb.mp4 out/pov_ball_thumbnail.png out/pov_ball_kohli_short.mp4
