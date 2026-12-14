#!/usr/bin/env bash
# "61. ONE MORE THAN SACHIN." (30 s). One file, no music: SFX only, so a song added in the YouTube Shorts editor carries it.
set -e
cd "$(dirname "$0")"
[ "$SKIP_RENDER" = 1 ] || SCENE=kohli61.html node render.js out/kohli61_silent.mp4 30
python3 audio_kohli61.py out/kohli61_sfx.wav
ffmpeg -y -v error -i out/kohli61_silent.mp4 -i out/kohli61_sfx.wav -c:v copy -af "volume=0.6" -c:a aac -b:a 256k -shortest -movflags +faststart out/kohli61_short.mp4
echo "-> out/kohli61_short.mp4"
