#!/usr/bin/env bash
# Build the finished Short: renders frames, synthesizes audio, muxes to MP4.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
node render.js out/video_silent.mp4 30
python3 audio.py out/soundtrack.wav
ffmpeg -y -v error -i out/video_silent.mp4 -i out/soundtrack.wav \
  -c:v copy -af alimiter=limit=0.7:level=disabled -c:a aac -b:a 192k -shortest -movflags +faststart out/golden_bat_short.mp4
echo "Built out/golden_bat_short.mp4"
