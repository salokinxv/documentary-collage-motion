#!/usr/bin/env bash
# Cross-platform (Linux/macOS) idempotent setup for documentary-collage-motion v2.1 environment
set -euo pipefail

export PATH="$HOME/.local/bin:$PATH"
PROJECT_DIR="${1:-.}"
VENV_DIR="${PROJECT_DIR}/.venv"

if [ ! -x "${VENV_DIR}/bin/python" ]; then
  if command -v uv >/dev/null 2>&1; then
    echo "[setup_env] Creating Python 3.12 venv via uv at ${VENV_DIR}..."
    uv venv "${VENV_DIR}" --python 3.12
    uv pip install --python "${VENV_DIR}/bin/python" \
      "rembg[cpu]" onnxruntime opencv-python-headless pillow numpy scipy scikit-image requests edge-tts
  else
    echo "[setup_env] Creating venv via python3 at ${VENV_DIR}..."
    python3 -m venv "${VENV_DIR}"
    "${VENV_DIR}/bin/pip" install --upgrade pip
    "${VENV_DIR}/bin/pip" install \
      "rembg[cpu]" onnxruntime opencv-python-headless pillow numpy scipy scikit-image requests edge-tts
  fi
fi

"${VENV_DIR}/bin/python" -c "
import rembg, onnxruntime, cv2, scipy, skimage, requests, edge_tts
print('[setup_env] Providers:', onnxruntime.get_available_providers())
print('[setup_env] Python media + TTS environment ready.')
"

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "[setup_env] WARNING: ffmpeg not found on PATH (Linux: static build to ~/.local/bin or apt install ffmpeg; macOS: brew install ffmpeg)" >&2
  exit 1
fi

if ! command -v node >/dev/null 2>&1; then
  echo "[setup_env] WARNING: node 18+ not found on PATH (required for npx -y hyperframes)" >&2
  exit 1
fi

echo "[setup_env] ffmpeg: $(ffmpeg -version | head -n 1)"
echo "[setup_env] node:   $(node -v)"
echo "[setup_env] Ensuring HyperFrames browser..."
npx -y hyperframes browser ensure >/dev/null 2>&1 || true
echo "[setup_env] All systems ready."
