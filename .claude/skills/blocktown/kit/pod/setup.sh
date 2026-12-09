#!/usr/bin/env bash
# Run ON the pod (Ubuntu + NVIDIA card), once per new pod:  bash tools/pod/setup.sh
# Installs Blender 4.5 LTS (in /workspace/blender, linked as `blender`) + ffmpeg + the libraries Blender needs
# headless, then checks the GPU, EGL and the CPU quota and prints the BT / W to use.
# Card: RTX 4090 / 5090 / a recent PRO card. Avoid the RTX 3090 (about 100x slower in our renders), the RTX 2000
# Ada, and any pod where nvidia-smi does not answer (no card = CPU rendering).
set -uo pipefail
export DEBIAN_FRONTEND=noninteractive
# some pods cannot reach archive.ubuntu.com over http: switch to an https mirror
for f in /etc/apt/sources.list.d/ubuntu.sources /etc/apt/sources.list; do
  [ -f "$f" ] && sed -i "s#http://archive.ubuntu.com/ubuntu#https://mirrors.edge.kernel.org/ubuntu#g; s#http://security.ubuntu.com/ubuntu#https://mirrors.edge.kernel.org/ubuntu#g" "$f"
done
apt-get update -qq || true
PKGS="wget xz-utils rsync ffmpeg python3 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libice6 libgl1
      libegl1 libglu1-mesa fonts-dejavu-core"
# one missing package makes a grouped install fail entirely (then no libEGL: the checker and Eevee break after the
# first shot): if it fails, install package by package
apt-get install -y -qq $PKGS >/dev/null 2>&1 || for p in $PKGS; do apt-get install -y -qq "$p" >/dev/null 2>&1 || echo "package not available: $p"; done
ls /usr/lib/x86_64-linux-gnu/libEGL.so.1 >/dev/null 2>&1 || echo "WARNING: libEGL.so.1 missing (checker and Eevee rendering will fail)"
mkdir -p /workspace && cd /workspace
if [ ! -x /workspace/blender/blender ]; then
  BASE=https://download.blender.org/release/Blender4.5/
  FILE=$(wget -qO- "$BASE" | grep -o 'blender-4\.5\.[0-9]*-linux-x64\.tar\.xz' | sort -V | tail -1)
  echo "Downloading $FILE"
  wget -q "$BASE$FILE" || curl -s -o "$FILE" "$BASE$FILE"
  tar -xf "$FILE" && rm "$FILE"
  mv blender-4.5.*-linux-x64 blender
fi
ln -sf /workspace/blender/blender /usr/local/bin/blender
blender --version | head -1
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader || echo "WARNING: no NVIDIA card answers: do not render on this pod"
# Eevee needs OpenGL/EGL on the card: is the NVIDIA EGL library there?
if ls /usr/lib/x86_64-linux-gnu/libEGL_nvidia.so* >/dev/null 2>&1; then echo "NVIDIA EGL: yes"; else echo "NVIDIA EGL: NO (Eevee may fall back to the CPU: render with Cycles)"; fi
# CPU quota of the container (the pod may show hundreds of cores but only allow a few)
CORES=$(nproc)
if [ -f /sys/fs/cgroup/cpu.max ]; then
  read Q P < /sys/fs/cgroup/cpu.max; [ "$Q" != "max" ] && CORES=$(( Q / P ))
elif [ -f /sys/fs/cgroup/cpu/cpu.cfs_quota_us ]; then
  Q=$(cat /sys/fs/cgroup/cpu/cpu.cfs_quota_us); P=$(cat /sys/fs/cgroup/cpu/cpu.cfs_period_us); [ "$Q" -gt 0 ] && CORES=$(( Q / P ))
fi
W=$(( CORES / 4 )); [ "$W" -lt 1 ] && W=1
echo "CPU: $(nproc) visible, $CORES allowed; $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2); load:$(uptime | sed 's/.*load average//')"
echo "Use: BT=4 W=$W"
