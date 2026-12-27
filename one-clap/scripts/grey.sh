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
   ffmpeg -v error -y -framerate 30 -i out/pics/%05d.jpg -framerate 30 -i out/words/element-%04d.png -i public/audio/mix.wav \
     -filter_complex '[0:v][1:v]overlay=shortest=1:format=auto,format=yuv420p[v]' -map '[v]' -map 2:a -c:v libx264 -threads 2 \
     -crf 15 -preset fast -c:a aac -b:a 256k -movflags +faststart review/G3/ONE-CLAP-G3.mp4 ;;
 *) exit 1 ;;
esac
