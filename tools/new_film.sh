#!/usr/bin/env bash
# Start a new film from the newest one: its engine, checks, sound and render scripts come along under a new name.
#
#   bash tools/new_film.sh NAME [FROM]      # e.g. bash tools/new_film.sh red-cord        FROM is on-the-wall if not given
set -euo pipefail
cd "$(dirname "$0")/.."; name="${1:?give the new film a short-name}" from="${2:-on-the-wall}"
[[ "$name" =~ ^[a-z0-9-]+$ ]] || { echo "only small letters, digits and -"; exit 1; }; [ ! -e "$name" ] || { echo "$name is already there"; exit 1; }
mkdir "$name"; tar -C "$from" --exclude=node_modules --exclude=out --exclude=build --exclude=cache --exclude=.venv --exclude=assets/map -cf - . | tar -C "$name" -xf -
grep -rlI --exclude-dir=node_modules -- "$from" "$name" | xargs -r sed -i "s/$from/$name/g"
echo "$name is ready. It still tells the old story: rewrite audio/score.py (it writes src/score.json), the sets and shots.h, Words.tsx, audio/narrate.py and casting.json, scripts/split.py and README.md."
