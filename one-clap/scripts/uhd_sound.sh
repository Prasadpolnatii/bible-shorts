#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p out
bash scripts/colour.sh sound
python3 audio/continuity.py
input=out/dialogue-mix.wav
target=I=-15:TP=-1.65:LRA=11
limit=alimiter=limit=0.70:attack=3:release=60:level=false:latency=true
stats=$(ffmpeg -hide_banner -nostats -i "$input" -af "$limit,loudnorm=$target:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
get() { printf '%s' "$stats" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
filter="$limit,loudnorm=$target:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset)"
ffmpeg -y -v error -i "$input" -af "$filter" -ar 48000 -c:a pcm_s24le out/continuous.wav
ffmpeg -y -v error -i out/continuous.wav -c:a aac -b:a 320k -movflags +faststart out/One-Clap-Audio.m4a
ffmpeg -hide_banner -nostats -i out/One-Clap-Audio.m4a -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E 'I:|Peak:'
