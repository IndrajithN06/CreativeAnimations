#!/usr/bin/env bash
# Prepend the thumbnail as the first 0.4 s of a Short (with a whoosh), so it can be picked as the cover on mobile.
# Usage: ./add_thumb_intro.sh in.mp4 thumbnail.png out.mp4
set -e
ffmpeg -y -v error -loop 1 -framerate 30 -t 0.4 -i "$2" -f lavfi -t 0.4 -i "anoisesrc=d=0.4:c=pink:a=0.5" -i "$1" -filter_complex \
  "[0:v]scale=1080:1920,format=yuv420p,setsar=1,fps=30[t];\
   [1:a]highpass=f=500,lowpass=f=7000,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.15,aformat=sample_rates=44100:channel_layouts=stereo[ta];\
   [2:v]setsar=1,fps=30[v];[2:a]aformat=sample_rates=44100:channel_layouts=stereo[a];\
   [t][ta][v][a]concat=n=2:v=1:a=1[ov][oa]" \
  -map "[ov]" -map "[oa]" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart "$3"
echo "-> $3"
