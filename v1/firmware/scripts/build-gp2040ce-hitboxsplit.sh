#!/usr/bin/env bash
# Build the HitboxSplit GP2040-CE firmware from Arch WSL.

set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
hitbox_root="$(cd "$script_dir/../.." && pwd)"

cd "$hitbox_root"

export SKIP_WEBBUILD="${SKIP_WEBBUILD:-FALSE}"
source firmware/env/archlinux-gp2040ce.sh
export PIP_CONSTRAINT="$HITBOX_ROOT/firmware/env/gp2040ce-python-constraints.txt"

config_dir="$GP2040CE_ROOT/configs/HitboxSplit"
build_dir="${1:-$HITBOX_ROOT/firmware/build/gp2040ce-hitboxsplit-py312}"

ensure_include() {
  local file="$1"
  local include="$2"
  local anchor="$3"

  if ! grep -qF "$include" "$file"; then
    sed -i "/$anchor/a $include" "$file"
  fi
}

# Pico SDK 2.1.1's pioasm headers rely on uint8_t/uint16_t but do not include
# cstdint directly. Arch's GCC 16 no longer lets that slip through transitively.
ensure_include "$PICO_SDK_PATH/tools/pioasm/pio_types.h" '#include <cstdint>' '#include <memory>'
ensure_include "$PICO_SDK_PATH/tools/pioasm/output_format.h" '#include <cstdint>' '#include <memory>'

mkdir -p "$config_dir"
cp firmware/source/gp2040ce-board-hitbox-split/BoardConfig.h "$config_dir/BoardConfig.h"

cmake -S "$GP2040CE_ROOT" \
  -B "$build_dir" \
  -G Ninja \
  -DPython3_EXECUTABLE="$HITBOX_PYTHON_EXECUTABLE"

cmake --build "$build_dir"

find "$build_dir" -maxdepth 1 -type f \
  \( -name '*.uf2' -o -name '*.elf' -o -name '*.bin' \) \
  -printf '%f %s bytes\n' | sort
