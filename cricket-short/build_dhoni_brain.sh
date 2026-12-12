#!/usr/bin/env bash
# "INSIDE THALA'S BRAIN" (30 s). One file, no music: SFX only, so a song added in the YouTube Shorts editor carries it.
set -e
cd "$(dirname "$0")"
[ "$SKIP_RENDER" = 1 ] || SCENE=dhoni_brain.html node render.js out/dhoni_brain_silent.mp4 30
python3 audio_dhoni_brain.py out/dhoni_brain_sfx.wav
ffmpeg -y -v error -i out/dhoni_brain_silent.mp4 -i out/dhoni_brain_sfx.wav -c:v copy -af "volume=0.6" -c:a aac -b:a 256k -shortest -movflags +faststart out/dhoni_brain_short.mp4
echo "-> out/dhoni_brain_short.mp4"
