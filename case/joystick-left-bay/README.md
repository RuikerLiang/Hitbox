# Joystick Left Bay Case

Derived from `case/no-joystick-current` and extended with a visual-left raised joystick podium.

Important files:

- `freecad/hitbox-split-joystick-left-bay.FCStd`
- `freecad/hitbox-split-joystick-left-bay.step`
- `reports/hitbox-split-joystick-left-bay-check.md`
- `source/hitbox-split-pcb-api-export.json`
- `scripts/build_hitbox_split_joystick_freecad.py`

First-pass joystick assumptions:

- Compatible with Sanwa JLF/JLX-style arcade lever geometry.
- JLF-P1 mounting plate reference: `95 x 53 x 1.6 mm`.
- Top shaft hole: `30 mm`.
- Mounting hole grid: `85 x 40 mm`, `4.2 mm` holes.
- Body clearance envelope: `70 x 60 x 38 mm`.
- Shaft reference: `9 x 32.5 mm`.
- Standard balltop reference: `35 mm`.
- Raised joystick podium wall: `35 mm` above the original thin stack.
- Raised joystick podium top plate: `3 mm`.
- The right button/PCB side remains the original thin stack; the joystick area rises upward as a local podium.
- Unified bottom plane with the right side: `z=0 mm`.
- Previous full-width bottom-padding version is archived under `case/archive/joystick-left-bay-bottom-padding-*`.
- 5Pin connector clearance is intentionally ignored in this version.

Reference links:

- Sanwa JLF-P1 mounting plate measurements: https://support.focusattack.com/hc/en-us/articles/360015744451-Sanwa-JLF-P1-Mounting-Plate-Measurements
- JLF-P1 compatible mounting plate product note: https://focusattack.com/jlf-p1-mounting-plate/
- Third-party CAD search result for Sanwa JLF-TP-8YT: https://grabcad.com/library/sanwa-jlf-tp-8yt-1
