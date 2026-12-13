#!/usr/bin/env bash
# "ONE JERSEY. 19 SEASONS." (38 s). One file, no music: SFX only, so a song added in the YouTube Shorts editor carries it.
set -e
cd "$(dirname "$0")"
[ "$SKIP_RENDER" = 1 ] || SCENE=kohli_loyal.html node render.js out/kohli_loyal_silent.mp4 30
python3 audio_kohli_loyal.py out/kohli_loyal_sfx.wav
ffmpeg -y -v error -i out/kohli_loyal_silent.mp4 -i out/kohli_loyal_sfx.wav -c:v copy -af "volume=0.6" -c:a aac -b:a 256k -shortest -movflags +faststart out/kohli_loyal_short.mp4
echo "-> out/kohli_loyal_short.mp4"
