#!/usr/bin/env bash
# Source this file from Arch WSL before configuring/building GP2040-CE.
# It intentionally does not write to ~/.bashrc, ~/.zshrc, or other global shell config.

set -euo pipefail

if [[ -n "${BASH_SOURCE[0]:-}" ]]; then
  _hitbox_env_file="${BASH_SOURCE[0]}"
else
  _hitbox_env_file="$0"
fi

export HITBOX_ROOT
HITBOX_ROOT="$(cd "$(dirname "$_hitbox_env_file")/../.." && pwd)"

export PICO_SDK_PATH="$HITBOX_ROOT/external/pico-sdk"
export GP2040CE_ROOT="$HITBOX_ROOT/external/gp2040-ce/GP2040-CE"
export HITBOX_BOARDCONFIG_ROOT="$HITBOX_ROOT/firmware/source/gp2040ce-board-hitbox-split"
export HITBOX_NODE_ROOT="$HITBOX_ROOT/external/node-v20.20.2-linux-x64"
export HITBOX_ARM_TOOLCHAIN_ROOT="$HITBOX_ROOT/external/arm-gnu-toolchain-15.2.rel1-x86_64-arm-none-eabi"
export HITBOX_PYTHON_EXECUTABLE="$HITBOX_ROOT/external/python/cpython-3.12.13-linux-x86_64-gnu/bin/python3.12"

if [[ -x "$HITBOX_ARM_TOOLCHAIN_ROOT/bin/arm-none-eabi-gcc" ]]; then
  export PATH="$HITBOX_ARM_TOOLCHAIN_ROOT/bin:$PATH"
  export PICO_TOOLCHAIN_PATH="$HITBOX_ARM_TOOLCHAIN_ROOT"
fi

if [[ -x "$HITBOX_NODE_ROOT/bin/node" ]]; then
  export PATH="$HITBOX_NODE_ROOT/bin:$PATH"
fi

# Minimal default: skip rebuilding the JavaScript Web Configurator so Node/npm
# are not needed during early firmware bring-up.
export SKIP_WEBBUILD="${SKIP_WEBBUILD:-TRUE}"
export SKIP_SUBMODULES="${SKIP_SUBMODULES:-FALSE}"
export GP2040_BOARDCONFIG="${GP2040_BOARDCONFIG:-HitboxSplit}"

printf 'HITBOX_ROOT=%s\n' "$HITBOX_ROOT"
printf 'PICO_SDK_PATH=%s\n' "$PICO_SDK_PATH"
printf 'GP2040CE_ROOT=%s\n' "$GP2040CE_ROOT"
printf 'GP2040_BOARDCONFIG=%s\n' "$GP2040_BOARDCONFIG"
printf 'SKIP_WEBBUILD=%s\n' "$SKIP_WEBBUILD"
if [[ -n "${PICO_TOOLCHAIN_PATH:-}" ]]; then
  printf 'PICO_TOOLCHAIN_PATH=%s\n' "$PICO_TOOLCHAIN_PATH"
fi
if command -v arm-none-eabi-gcc >/dev/null 2>&1; then
  printf 'ARM_GCC=%s\n' "$(command -v arm-none-eabi-gcc)"
fi
if command -v node >/dev/null 2>&1; then
  printf 'NODE=%s\n' "$(command -v node)"
fi
if command -v npm >/dev/null 2>&1; then
  printf 'NPM=%s\n' "$(command -v npm)"
fi
if [[ -x "$HITBOX_PYTHON_EXECUTABLE" ]]; then
  printf 'PYTHON=%s\n' "$HITBOX_PYTHON_EXECUTABLE"
fi
