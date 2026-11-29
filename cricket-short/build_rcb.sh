#!/usr/bin/env bash
# Episode 4: "Ee Sala Cup Namdu" (RCB win IPL 2025) -> out/rcb_ee_sala_cup_namdu_short.mp4
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
SCENE=rcb.html node render.js out/rcb_silent.mp4 30
python3 audio_rcb.py out/rcb_soundtrack.wav
ffmpeg -y -v error -i out/rcb_silent.mp4 -i out/rcb_soundtrack.wav \
  -c:v copy -af alimiter=limit=0.6:level=disabled,volume=0.75 -c:a aac -b:a 192k -shortest -movflags +faststart out/rcb_ee_sala_cup_namdu_short.mp4
echo "Built out/rcb_ee_sala_cup_namdu_short.mp4"
