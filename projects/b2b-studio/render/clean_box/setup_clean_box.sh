#!/bin/bash
# Installs LTX-2.5 on a clean GPU box with the exact versions in versions.env, requirements.lock and models.lock.
# Stops on the first mismatch. Safe to run again after an interruption. Usage: bash setup_clean_box.sh
# Local rehearsal without a GPU or model files: WORK=/some/empty/dir REHEARSAL=1 PORT=8199 bash setup_clean_box.sh
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); WORK=${WORK:-/workspace}; PORT=${PORT:-8188}; REHEARSAL=${REHEARSAL:-0}
source "$HERE/versions.env"
C=$WORK/ComfyUI; V=$WORK/venv; mkdir -p "$WORK"
say() { echo "$(date +%T) $*"; }
stop() { say "STOP: $*"; exit 1; }
trap 'say "STOP: failed at line $LINENO"' ERR

say "1/7 checks"
if [ "$REHEARSAL" = 0 ]; then
  command -v nvidia-smi >/dev/null || stop "no NVIDIA GPU on this box"
  DRIVER=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1)
  [ "${DRIVER%%.*}" -ge "$MIN_DRIVER" ] || stop "driver $DRIVER is older than $MIN_DRIVER; rent another box"
  FREE=$(df -BG --output=avail "$WORK" | tail -1 | tr -dc 0-9); [ "$FREE" -ge 70 ] || [ -d "$C/models" ] || stop "only ${FREE} GB free, 70 GB needed"
fi
if curl -sf -m 5 "http://127.0.0.1:$PORT/system_stats" >/dev/null; then stop "something already answers on port $PORT; this must be a clean box"; fi

say "2/7 system tools"
TOOLS="git curl ffmpeg"; [ "$REHEARSAL" = 1 ] || TOOLS="$TOOLS aria2c"
NEED=(); for t in $TOOLS; do command -v $t >/dev/null || NEED+=("${t/aria2c/aria2}"); done
if [ ${#NEED[@]} -gt 0 ]; then
  [ "$REHEARSAL" = 0 ] || stop "install first: ${NEED[*]}"
  apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "${NEED[@]}"
fi

say "3/7 Python $PYTHON_VERSION"
UV=$WORK/uvtool/bin/uv
if [ ! -x "$UV" ]; then python3 -m venv "$WORK/uvtool"; "$WORK/uvtool/bin/pip" install -q "uv==$UV_VERSION"; fi
[ -x "$V/bin/python" ] || "$UV" venv -q --python "$PYTHON_VERSION" --managed-python "$V"
[ "$("$V/bin/python" -c 'import platform; print(platform.python_version())')" = "$PYTHON_VERSION" ] || stop "wrong Python in $V"

say "4/7 packages (exact versions, checksums enforced)"
"$UV" pip sync -q --python "$V/bin/python" --require-hashes --index https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match "$HERE/requirements.lock"

say "5/7 ComfyUI and LTXVideo at fixed commits"
fetch() { # repo commit folder
  if [ ! -d "$3/.git" ]; then git init -q "$3"; git -C "$3" remote add origin "$1"; fi
  if [ "$(git -C "$3" rev-parse -q --verify HEAD || true)" != "$2" ]; then git -C "$3" fetch -q --depth 1 origin "$2"; git -C "$3" checkout -q --detach "$2"; fi
  [ "$(git -C "$3" rev-parse HEAD)" = "$2" ] || stop "$3 is not at $2"
  [ -z "$(git -C "$3" status --porcelain --untracked-files=no)" ] || stop "$3 has changed files"
}
fetch "$COMFY_REPO" "$COMFY_COMMIT" "$C"; fetch "$LTXV_REPO" "$LTXV_COMMIT" "$C/custom_nodes/ComfyUI-LTXVideo"

say "6/7 model files (about 38 GB, checksums enforced)"
if [ "$REHEARSAL" = 0 ]; then
  while read -r sha size path; do
    case "$sha" in ''|\#*) continue;; esac
    f=$C/models/$path; mkdir -p "$(dirname "$f")"
    if [ ! -f "$f" ] || [ -f "$f.aria2" ]; then
      for try in 1 2 3 4 5; do aria2c -q -c -x 16 -s 16 -k 20M --file-allocation=none -d "$(dirname "$f")" -o "$(basename "$f")" "https://huggingface.co/$MODEL_REPO/resolve/$MODEL_REV/$path" && break; say "retry $try: $path"; sleep 10; done
    fi
    [ "$(stat -c %s "$f")" = "$size" ] || stop "$path has the wrong size"
    echo "$sha  $f" | sha256sum -c --quiet || stop "$path has the wrong checksum"
    say "model OK: $path"
  done < "$HERE/models.lock"
else say "rehearsal: models skipped"; fi

say "7/7 start ComfyUI and check it"
[ "$REHEARSAL" = 0 ] && CPU=() || CPU=(--cpu)
[ "$REHEARSAL" = 1 ] || "$V/bin/python" -c 'import torch; assert torch.cuda.is_available(), "PyTorch cannot see the GPU"'
cd "$C"; HF_HUB_OFFLINE=1 nohup "$V/bin/python" main.py --listen 127.0.0.1 --port "$PORT" ${CPU[@]+"${CPU[@]}"} > "$WORK/comfy.log" 2>&1 &
echo $! > "$WORK/comfy.pid"
for i in $(seq 90); do curl -sf -m 5 "http://127.0.0.1:$PORT/system_stats" >/dev/null && break; kill -0 "$(cat "$WORK/comfy.pid")" 2>/dev/null || stop "ComfyUI ended, see $WORK/comfy.log"; sleep 2; done
"$V/bin/python" "$HERE/build_record.py" "$HERE" "$WORK" "$PORT" "$REHEARSAL"
say "SETUP_DONE. Record: $WORK/BUILD_RECORD.json"
