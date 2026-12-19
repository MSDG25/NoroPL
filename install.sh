#!/bin/bash
set -e
cd "$(dirname "$0")"
source ./env.sh
python3 -B - <<'PY'
import platform
if platform.machine() not in ('aarch64','arm64'):raise SystemExit('Gemstone O1 ARM64 üzerinde çalıştırın.')
import numpy,cv2,onnxruntime as ort
from camera_frame_gate import gst_modules
gst,_=gst_modules()
for name in ('v4l2src','videoconvert','identity','appsink'):
 if not gst.ElementFactory.find(name):raise SystemExit('GStreamer eksik: '+name)
if 'TIDLExecutionProvider' not in ort.get_available_providers():raise SystemExit('TI EdgeAI SDK ve TIDL destekli ONNX Runtime gerekli.')
print('ORT',ort.__version__, 'OpenCV',cv2.__version__)
PY
if command -v gcc >/dev/null; then
 gcc -O3 -ffp-contract=off -shared -fPIC edge.c -o edge.so.new && mv edge.so.new edge.so || echo 'Yerel derleme başarısız'
fi
if [[ -n "${1:-}" ]]; then
 python3 -B assets.py import "$1"
elif [[ -L .assets/current ]]; then
 bash run.sh --check
else
 tmp=$(mktemp -d)
 trap 'rm -rf -- "$tmp"' EXIT
 git clone --depth 1 --filter=blob:none --no-checkout https://github.com/MSDG25/NoroPL-Training.git "$tmp/repo"
 git -C "$tmp/repo" checkout HEAD -- deploy
 python3 -B assets.py import "$tmp/repo/deploy"
fi
