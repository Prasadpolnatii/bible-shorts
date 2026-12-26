#!/bin/bash
# View the complete film at ten pictures a second before committing to full size.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p out/small
last=$(python3 -c 'import json;print(round(30*json.load(open("src/score.json"))["duration"])-1)')
build/lens frames out/small 144 256 0 "$last" 3
npx remotion render Proof out/type --sequence --image-format=png --scale=0.2 --concurrency=2 --log=error --muted
ffmpeg -loglevel error -y -framerate 10 -pattern_type glob -i 'out/small/*.jpg' -framerate 10 -pattern_type glob -i 'out/type/*.png' -i public/audio/mix.wav -filter_complex '[1:v]scale=144:256[type];[0:v][type]overlay=shortest=1' -c:v libx264 -crf 15 -pix_fmt yuv420p -c:a aac -shortest out/proof.mp4
