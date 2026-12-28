#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/uhd_edit.py --wait
# The smaller browser copy is decoded from the completed 4K master.
ffmpeg -nostdin -v error -stats_period 10 -stats -xerror -y -threads 2 -filter_threads 2 -i out/One-Clap-4K.mp4 \
  -vf 'scale=720:1280:flags=fast_bilinear' -c:v libx264 -threads 2 -preset veryfast -crf 17 -maxrate 7M -bufsize 12M \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -pix_fmt yuv420p -c:a copy -movflags +faststart out/One-Clap-Mobile.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,bit_rate -of csv=p=0 out/One-Clap-4K.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,bit_rate -of csv=p=0 out/One-Clap-Mobile.mp4
