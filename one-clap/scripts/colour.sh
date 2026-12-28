#!/usr/bin/env bash
# 270 x 480 G3 colour alternate. Keep the original G3 and G2 deliverables.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p out cache review/colour
export LENS_CACHE=cache/g3 LENS_SCORE=out/g3-clock.json LENS_THREADS=2 LENS_SPP=2 LENS_BOUNCES=0 G3_COLOUR=1
case "$1" in
 build) bash scripts/grey.sh build ;;
 words) node_modules/.bin/remotion render ColourWords out/colourWords --scale=0.25 --sequence --image-format=png --muted --concurrency=1 ;;
 frames) build/g3 frames out/colour 270 480 "${2:-0}" "${3:-2399}" ;;
 sound)
   bash scripts/listen.sh
   cmp out/ONE-CLAP-G2.mp3 review/G2/ONE-CLAP-G2.mp3
   python3 audio/voice.py
   python3 audio/subscribe.py ;;
 finish)
   python3 scripts/g3_edit.py --colour | ffmpeg -v error -y -f rawvideo -pixel_format bgr24 -video_size 270x480 -framerate 30 -i - \
     -i out/colour.wav -map 0:v -map 1:a -c:v libx264 -pix_fmt yuv420p -threads 2 -crf 15 -preset fast -c:a aac -b:a 320k \
     -movflags +faststart out/colour.mp4
   python3 checks/g3.py out/colour.mp4 --colour
   cp out/colour.mp4 review/colour/ONE-CLAP-Colour.mp4
   python3 scripts/g3_review.py --colour ;;
 *) exit 1 ;;
esac
