# Needs python3 with numpy, scipy, pillow, opencv-python-headless and pyshp.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p assets/map cache/tiles
for try in 1 2 3; do python3 map/build_map.py cache/tiles assets/map && break; [ $try = 3 ] && exit 1; sleep 20; done
ls -la assets/map
