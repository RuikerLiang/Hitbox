# Firmware

This directory is reserved for project-owned firmware work:

- `source/`: custom firmware source or a future GP2040-CE fork/submodule wrapper.
- `configs/`: board config, pin mapping notes, and build inputs.
- `build/`: local build output, ignored by git.
- `env/`: project-local shell environment for WSL builds.

Downloaded third-party firmware artifacts are not kept here. The current GP2040-CE FlatboxRev5 UF2 release artifact is stored under:

- `external/gp2040-ce/downloads/`

Use `scripts/download-gp2040ce.ps1` to refresh that release artifact.

Current custom firmware planning file:

- `configs/hitbox-split-gp2040ce-plan.md`

Current custom firmware source:

- `source/gp2040ce-board-hitbox-split/BoardConfig.h`

Arch WSL environment:

```bash
cd /mnt/d/zkr/WorkSpace/hitbox
source firmware/env/archlinux-gp2040ce.sh
```

This sets `PICO_SDK_PATH` to `external/pico-sdk` for the current shell only.

The verified build path uses project-local dependencies:

- GP2040-CE source: `external/gp2040-ce/GP2040-CE` at `v0.7.12`
- Pico SDK: `external/pico-sdk` at tag `2.1.1`
- Node/npm: `external/node-v20.20.2-linux-x64`
- Python: `external/python/cpython-3.12.13-linux-x86_64-gnu`
- Arm GNU Toolchain: `external/arm-gnu-toolchain-15.2.rel1-x86_64-arm-none-eabi`

Build from Windows:

```powershell
wsl.exe -d archlinux --cd /mnt/d/zkr/WorkSpace/hitbox -- bash firmware/scripts/build-gp2040ce-hitboxsplit.sh /mnt/d/zkr/WorkSpace/hitbox/firmware/build/gp2040ce-hitboxsplit-sdk211-gcc16
```

Latest verified output:

- `build/gp2040ce-hitboxsplit-sdk211-gcc16/GP2040-CE_0.7.12_HitboxSplit.uf2`
- `build/gp2040ce-hitboxsplit-sdk211-gcc16/GP2040-CE_0.7.12_HitboxSplit.bin`
- `build/gp2040ce-hitboxsplit-sdk211-gcc16/GP2040-CE_0.7.12_HitboxSplit.elf`

The script keeps the build environment project-local and applies the current
Pico SDK 2.1.1 / Arch GCC 16 `pioasm` compatibility fix before configuring
CMake.

Web Config / WebView note:

GP2040-CE's "webview" role in this project is the Web Configurator web UI. It
is built from GP2040-CE `www/`, packed into `lib/httpd/fsdata.c`, and served by
the firmware over USB/RNDIS in Web Config mode. It is useful during bring-up
because pins, display settings, SOCD, profiles, and add-ons can be checked or
adjusted without reflashing. Once the firmware is frozen it is less critical,
but release builds should keep WebBuild enabled so the embedded UI is present.
