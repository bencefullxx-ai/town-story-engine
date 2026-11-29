#!/usr/bin/env bash
# Prepares a GPU server (RunPod pod or any Ubuntu/Debian machine with an NVIDIA card) for town-story-engine
# renders. Sent over SSH by `python make_video.py gpu setup`; safe to run again (skips what is already done).
#   TSE_DIR         where the project copy lives        (default /workspace/town-story-engine)
#   BLENDER_VERSION Blender to install                   (default 5.2.5, same as on your computer)
#   BLENDER_ROOT    where Blender is unpacked             (default /workspace/blender; "current" -> that version)
# /workspace is RunPod's volume: it survives pod restarts, so Blender and the project are downloaded only once.
set -euo pipefail
DIR="${TSE_DIR:-/workspace/town-story-engine}"
VER="${BLENDER_VERSION:-5.2.5}"
BROOT="${BLENDER_ROOT:-/workspace/blender}"
SUDO=""
[ "$(id -u)" -ne 0 ] && SUDO="sudo"

echo "== GPU"
if ! nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader; then
    echo "NO_NVIDIA_GPU: nvidia-smi failed, this server has no usable NVIDIA card"
    exit 2
fi

echo "== system libraries Blender needs"
PKGS="libegl1 libegl-mesa0 libgl1 libglvnd0 libvulkan1 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0
      libsm6 libice6 libx11-6 libxext6 xz-utils tar curl ca-certificates python3 procps"
[ "${TSE_POST:-0}" = "1" ] && PKGS="$PKGS ffmpeg python3-pip"     # whole pipeline on the server (pod mode)
need=""
for p in $PKGS; do dpkg -s "$p" >/dev/null 2>&1 || need="$need $p"; done
if [ -n "$need" ]; then
    echo "installing:$need"
    export DEBIAN_FRONTEND=noninteractive
    $SUDO apt-get update -qq
    # shellcheck disable=SC2086
    $SUDO apt-get install -y -qq --no-install-recommends $need >/dev/null
else
    echo "all present"
fi

echo "== Blender $VER"
BDIR="$BROOT/blender-$VER-linux-x64"
if [ ! -x "$BDIR/blender" ]; then
    mkdir -p "$BROOT"
    URL="https://download.blender.org/release/Blender${VER%.*}/blender-$VER-linux-x64.tar.xz"
    echo "downloading $URL"
    curl -fL --retry 3 --progress-bar -o "$BROOT/blender.tar.xz" "$URL"
    tar -xJf "$BROOT/blender.tar.xz" -C "$BROOT"
    rm -f "$BROOT/blender.tar.xz"
fi
ln -sfn "$BDIR" "$BROOT/current"
"$BROOT/current/blender" --version 2>/dev/null | head -1

echo "== NVIDIA graphics libraries (EEVEE draws on the card only with these)"
mkdir -p "$DIR/jobs"
EGL_NV="$(ldconfig -p 2>/dev/null | grep -o '/[^ ]*libEGL_nvidia\.so[^ ]*' | head -1 || true)"
VJSON=/usr/share/glvnd/egl_vendor.d/10_nvidia.json
if [ -n "$EGL_NV" ]; then
    if [ ! -f "$VJSON" ]; then
        $SUDO mkdir -p "$(dirname "$VJSON")"
        printf '{"file_format_version":"1.0.0","ICD":{"library_path":"libEGL_nvidia.so.0"}}\n' | $SUDO tee "$VJSON" >/dev/null
    fi
    echo "found $EGL_NV"
    echo "export __EGL_VENDOR_LIBRARY_FILENAMES=$VJSON" > "$DIR/.gpu_env"
else
    echo "NO_NVIDIA_EGL: the pod was started without NVIDIA graphics libraries (only compute)."
    echo "  EEVEE would fall back to the CPU; Cycles still uses the GPU. For EEVEE on the card, set the pod"
    echo "  environment variable NVIDIA_DRIVER_CAPABILITIES=all and restart the pod."
    : > "$DIR/.gpu_env"
fi
echo "SETUP_DONE"
