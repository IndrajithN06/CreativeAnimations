#!/usr/bin/env bash
# Episode 5: "IPL Auction: Anime Battle Arc" -> out/auction_battle_arc_short.mp4
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
SCENE=auction.html node render.js out/auction_silent.mp4 30
python3 audio_auction.py out/auction_soundtrack.wav
ffmpeg -y -v error -i out/auction_silent.mp4 -i out/auction_soundtrack.wav \
  -c:v copy -af alimiter=limit=0.6:level=disabled,volume=0.75 -c:a aac -b:a 192k -shortest -movflags +faststart out/auction_battle_arc_short.mp4
echo "Built out/auction_battle_arc_short.mp4"
