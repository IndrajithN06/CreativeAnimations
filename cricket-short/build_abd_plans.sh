#!/usr/bin/env bash
# "PLAN A TO PLAN Z" — ABD's 31-ball ODI hundred (30 s). Frame 1 is already moving: the six through the whiteboard is the hook.
set -e
cd "$(dirname "$0")"
SCENE=abd_plan.html node render.js out/abd_plans_silent.mp4 30
python3 audio_abd_plans.py out/abd_plans_soundtrack.wav
ffmpeg -y -v error -i out/abd_plans_silent.mp4 -i out/abd_plans_soundtrack.wav -c:v copy \
  -af "volume=1.15,alimiter=limit=0.89:level=disabled:attack=1:release=60" -c:a aac -b:a 256k -shortest -movflags +faststart out/abd_plan_a_to_z_short.mp4
echo "-> out/abd_plan_a_to_z_short.mp4"
