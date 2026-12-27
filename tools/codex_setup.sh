#!/usr/bin/env bash
# Make a Codex cloud computer (Debian 13) ready: engine tools, Python, the narrator's voice, the engine, the titles.
# Safe to run again: what is already there is kept. The first time takes several minutes.
#
#   bash tools/codex_setup.sh [FILM] && source /workspace/scratch/golden-env.sh        # FILM: the folder you work in, on-the-wall if not given; run it again when you change the film
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd); film=$root/${1:-on-the-wall}; base=${SCRATCH:-/workspace/scratch}; sys=$base/golden-tools
mkdir -p "$sys"/{lists/partial,archives/partial}
export UV_HTTP_TIMEOUT=600 HF_HUB_DISABLE_XET=1 HF_HUB_DOWNLOAD_TIMEOUT=600 OMP_NUM_THREADS=2
for tool in uv gh ffmpeg ffprobe g++ node npm curl; do command -v "$tool" > /dev/null || { echo "missing: $tool"; exit 1; }; done

# signed Debian packages, unpacked without sudo
echo 'deb [signed-by=/usr/share/keyrings/debian-archive-keyring.gpg] https://deb.debian.org/debian trixie main' > "$sys/debian.list"
apt_local() {
  apt-get -o Dir::Etc::sourcelist="$sys/debian.list" -o Dir::Etc::sourceparts=- -o Dir::State::lists="$sys/lists" -o Dir::Cache="$sys" \
    -o Debug::NoLocking=true -o Acquire::Languages=none -o Acquire::Retries=3 "$@"
}
if [ ! -e "$sys/ready" ]; then
  apt_local update
  apt_local --download-only --no-install-recommends -y install libembree-dev libstb-dev libjpeg-dev fluidsynth fluid-soundfont-gm
  for f in "$sys"/archives/*.deb; do [ ! -f "$f" ] || dpkg-deb -x "$f" "$sys"; done
  for lib in libembree4.so.4 libjpeg.so.62; do d="$sys/usr/lib/x86_64-linux-gnu/$lib"; [ -e "$d" ] || ln -sf "/usr/lib/x86_64-linux-gnu/$lib" "$d"; done
  touch "$sys/ready"
fi

cat > "$base/golden-env.sh" <<E2
export GOLDEN=$film
export VOICE=$base/voice/bin/python
export OIDN=$base/oidn
export HF_HUB_DISABLE_XET=1 HF_HUB_DOWNLOAD_TIMEOUT=600 OMP_NUM_THREADS=2
tools=$sys/usr
export CPATH="\$tools/include:\$tools/include/x86_64-linux-gnu\${CPATH:+:\$CPATH}"
export LIBRARY_PATH="\$tools/lib/x86_64-linux-gnu\${LIBRARY_PATH:+:\$LIBRARY_PATH}"
export LD_LIBRARY_PATH="\$tools/lib/x86_64-linux-gnu\${LD_LIBRARY_PATH:+:\$LD_LIBRARY_PATH}"
export PATH="\$GOLDEN/.venv/bin:\$tools/bin:\$PATH"
if [ -x /usr/bin/chromium ]; then export REMOTION_BROWSER_EXECUTABLE=/usr/bin/chromium; fi
E2
source "$base/golden-env.sh"

# orchestra.py asks for the sound font at its usual place: lead fluidsynth to the unpacked one
if [ -f "$tools/bin/fluidsynth" ] && [ ! -f "$tools/bin/fluidsynth.real" ]; then
  mv "$tools/bin/fluidsynth" "$tools/bin/fluidsynth.real"
  printf '#!/bin/bash\na=(); for x in "$@"; do a+=("${x/#\\/usr\\/share\\/sounds\\/sf2\\//%s/share/sounds/sf2/}"); done\nexec %s/bin/fluidsynth.real "${a[@]}"\n' "$tools" "$tools" > "$tools/bin/fluidsynth"
  chmod +x "$tools/bin/fluidsynth"
fi
test -s "$tools/share/sounds/sf2/FluidR3_GM.sf2"

cd "$film"
[ -x .venv/bin/python ] || uv venv --python 3.12 .venv
uv pip install -q --python .venv/bin/python numpy scipy pillow opencv-python-headless pyshp soundfile
[ -x "$VOICE" ] || uv venv --python 3.11 "$base/voice"
uv pip install -q --python "$VOICE" --index https://download.pytorch.org/whl/cpu --index-strategy unsafe-first-match torch==2.6.0+cpu torchaudio==2.6.0+cpu chatterbox-tts==0.1.7 faster-whisper==1.2.1 setuptools==80.9.0
"$VOICE" - <<'PY'
from concurrent.futures import ThreadPoolExecutor
from huggingface_hub import hf_hub_download
from faster_whisper.utils import download_model
with ThreadPoolExecutor(4) as pool:
    jobs = [pool.submit(download_model, "small.en")] + [pool.submit(hf_hub_download, "ResembleAI/chatterbox", f) for f in "ve.safetensors t3_cfg.safetensors s3gen.safetensors tokenizer.json conds.pt".split()]
    for j in jobs: j.result()
PY
bash scripts/tools.sh "$OIDN"
bash lens/build.sh
[ -d node_modules/remotion ] || npm ci --no-audit --no-fund --loglevel=error
[ -n "${REMOTION_BROWSER_EXECUTABLE:-}" ] || npx remotion browser ensure
echo "Ready. In every new shell: source $base/golden-env.sh"
