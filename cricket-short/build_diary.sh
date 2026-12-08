#!/usr/bin/env bash
# Episode 16: "Dear Diary - by Virat Kohli's Bat"
set -e
cd "$(dirname "$0")"
SCENE=diary.html node render.js out/diary_silent.mp4 30
python3 audio_diary.py out/diary_soundtrack.wav
ffmpeg -y -v error -i out/diary_silent.mp4 -i out/diary_soundtrack.wav -c:v copy \
  -af "volume=1.15,alimiter=limit=0.89:level=disabled:attack=1:release=60" -c:a aac -b:a 256k -shortest -movflags +faststart out/dear_diary_kohli_bat_short.mp4
echo "-> out/dear_diary_kohli_bat_short.mp4"
