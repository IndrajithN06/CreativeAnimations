#!/usr/bin/env bash
# "GAMBHIR vs KOHLI — Rivals or Brothers?" (30 s). One file, no music: quiet SFX only, so a song added
# in the YouTube Shorts editor carries it.
set -e
cd "$(dirname "$0")"
[ "$SKIP_RENDER" = 1 ] || SCENE=gk.html node render.js out/gk_silent.mp4 30
python3 audio_gk.py out/gk_sfx.wav
ffmpeg -y -v error -i out/gk_silent.mp4 -i out/gk_sfx.wav -c:v copy -af "volume=0.6" -c:a aac -b:a 256k -shortest -movflags +faststart out/gambhir_vs_kohli_short.mp4
echo "-> out/gambhir_vs_kohli_short.mp4"
