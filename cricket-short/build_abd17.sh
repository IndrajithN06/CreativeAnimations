#!/usr/bin/env bash
# "17" — AB de Villiers x Bengaluru (33 s, music only, no voice). Two cuts:
#   out/abd17_short.mp4          full score + crowd + SFX
#   out/abd17_short_nomusic.mp4  crowd / rain / impacts only, quieter, for adding a song in the Shorts editor
set -e
cd "$(dirname "$0")"
[ "$SKIP_RENDER" = 1 ] || SCENE=abd17.html node render.js out/abd17_silent.mp4 33
python3 audio_abd17.py out/abd17_music.wav
NOMUSIC=1 python3 audio_abd17.py out/abd17_nomusic.wav
ffmpeg -y -v error -i out/abd17_silent.mp4 -i out/abd17_music.wav -c:v copy \
  -af "volume=1.15,alimiter=limit=0.89:level=disabled:attack=1:release=60" -c:a aac -b:a 256k -shortest -movflags +faststart out/abd17_short.mp4
ffmpeg -y -v error -i out/abd17_silent.mp4 -i out/abd17_nomusic.wav -c:v copy \
  -af "volume=0.55" -c:a aac -b:a 256k -shortest -movflags +faststart out/abd17_short_nomusic.mp4
echo "-> out/abd17_short.mp4 + out/abd17_short_nomusic.mp4"
