#!/usr/bin/env bash
# Audio-only G2 export. Match the film master while keeping the loop sample-accurate.
set -euo pipefail
mkdir -p out
input=public/audio/mix.wav
target=I=-15:TP=-1.6:LRA=11
limit=alimiter=limit=0.70:attack=3:release=60:level=false:latency=true
stats=$(ffmpeg -hide_banner -nostats -i "$input" -af "$limit,loudnorm=$target:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
get() { printf '%s' "$stats" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
filter="$limit,loudnorm=$target:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset)"
ffmpeg -y -v error -i "$input" -af "$filter" -ar 48000 -c:a pcm_s16le out/ONE-CLAP-G2.wav
ffmpeg -y -v error -i out/ONE-CLAP-G2.wav -c:a libmp3lame -b:a 256k out/ONE-CLAP-G2.mp3
ffmpeg -hide_banner -nostats -i out/ONE-CLAP-G2.wav -af loudnorm=print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p'
