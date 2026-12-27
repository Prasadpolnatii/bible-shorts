#!/usr/bin/env bash
# Usage: bash scripts/grey.sh build | words | frames [first last] | finish
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p out cache review/G3
export LENS_CACHE=cache/g3 LENS_SCORE=out/g3-clock.json LENS_THREADS=2 LENS_SPP=2 LENS_BOUNCES=0
case "$1" in
 build) python3 scripts/g3_clock.py; node checks/hooks.mjs; bash lens/build.sh g3 ;;
 words) node_modules/.bin/remotion render Words out/words --scale=0.25 --sequence --image-format=png --muted --concurrency=2 ;;
 frames) build/g3 frames out/pics 270 480 "${2:-0}" "${3:-2399}" ;;
 finish)
   bash scripts/listen.sh
   cmp out/ONE-CLAP-G2.mp3 review/G2/ONE-CLAP-G2.mp3
   python3 scripts/g3_edit.py | ffmpeg -v error -y -f rawvideo -pixel_format bgr24 -video_size 270x480 -framerate 30 -i - \
     -i out/ONE-CLAP-G2.wav -map 0:v -map 1:a -c:v libx264 -pix_fmt yuv420p -threads 2 -crf 15 -preset fast -c:a aac -b:a 320k \
     -movflags +faststart out/grey.mp4
   python3 checks/g3.py out/grey.mp4
   cp out/grey.mp4 review/G3/ONE-CLAP-G3.mp4
   ffmpeg -v error -y -i out/grey.mp4 -i out/ONE-CLAP-G2.wav -map 0:v -map 1:a -c copy out/G3-original-audio.mov ;;
 *) exit 1 ;;
esac
