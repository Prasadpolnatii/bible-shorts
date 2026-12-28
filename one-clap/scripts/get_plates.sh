#!/usr/bin/env bash
# Resume a One Clap colour render from its workflow release.
set -eu
cd "$(dirname "$0")/.."
id="${1:?supply the Render a film run number}"
mkdir -p out/{arriving,plates}
python3 scripts/split.py 40 >out/uhd-split.json
gh api "repos/{owner}/{repo}/releases/tags/render-$id" --jq '.assets[] | [.name,.size] | @tsv' >out/available
while read -r name bytes; do
  [[ $name =~ ^[0-9]{5}\.mp4$ ]] || continue
  [ -s "out/plates/$name" ] && continue
  gh release download "render-$id" -p "$name" -D out/arriving --clobber || continue
  f="out/arriving/$name"
  [[ $(stat -c %s "$f") = "$bytes" ]] || continue
  python3 - "$f" <<'PY'
import json,sys,subprocess as sp,pathlib
movie=pathlib.Path(sys.argv[1])
piece=next(p for p in json.load(open('out/uhd-split.json')) if p['from']==int(movie.stem))
info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-count_packets','-of','json',str(movie)]))['streams'][0]
assert (info['width'],info['height'],info['r_frame_rate'],int(info['nb_read_packets']))==(2160,3840,'30/1',piece['to']-piece['from']+1)
print('Verified',piece,flush=True)
PY
  mv "$f" "out/plates/$name"
done <out/available
