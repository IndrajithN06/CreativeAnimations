#!/usr/bin/env bash
# Episode 14: "THE HELICOPTER EXPRESS" (MS Dhoni's journey, told as a train ride)
set -e
cd "$(dirname "$0")"
SCENE=heli.html node render.js out/heli_silent.mp4 30
python3 audio_heli.py out/heli_soundtrack.wav
ffmpeg -y -v error -i out/heli_silent.mp4 -i out/heli_soundtrack.wav -c:v copy \
  -af "volume=1.15,alimiter=limit=0.89:level=disabled:attack=1:release=60" -c:a aac -b:a 256k -shortest -movflags +faststart out/helicopter_express_short.mp4
echo "-> out/helicopter_express_short.mp4"
