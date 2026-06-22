# Component 3D Model And Datasheet Sources

Last checked: 2026-06-22

Purpose: collect the exact component models and mechanical parameters needed to build the acrylic/CNC enclosure model.

## EasyEDA API Evidence

Read-only API check was run with two connected EasyEDA windows:

- `pcb-hitbox-joy-left-schematic-only`
- `pcb-hitbox-joy-right-100x100-clean`

Only `PCB1` was opened for inspection. No PCB or schematic objects were modified.

### Components Found In Current PCB Projects

| Board | Ref | Actual part from EasyEDA | Supplier / code | Layer | Notes |
|---|---|---|---|---|---|
| Left | `CN1` | JST `S5B-XH-A(LF)(SN)` | LCSC `C263757` | bottom | 5Pin joystick connector, right-angle XH 2.5mm |
| Left | `J1` | XUNPU `FPC-05F-12PH20` | no normalized C-code in left project, but same part family as `C2856799` | bottom | 12P 0.5mm FPC connector |
| Left | `OLED1` | HS `HS91L02W2C01` | LCSC `C5248081` | top | 0.91 inch 128x32 I2C OLED, SSD1306 |
| Left | `SW1..SW6` | `SW_Kailh_MX_optional_2pin` + `Kailh_socket_MX_optional` | custom footprint, no supplier code bound | top footprint / bottom socket | MX-compatible hot-swap socket footprint |
| Right | `FPC1` | XUNPU `FPC-05F-12PH20` | LCSC `C2856799` | bottom | 12P 0.5mm FPC connector |
| Right | `U1` | Waveshare `RP2040-Zero` | LCSC `C5350143` | bottom | MCU module, USB-C exits right |
| Right | `SW7..SW16` | `SW_Kailh_MX_optional_2pin` + `Kailh_socket_MX_optional` | custom footprint, no supplier code bound | top footprint / bottom socket | MX-compatible hot-swap socket footprint |

## Model Source Priority

1. Use the EasyEDA-bound 3D model if the project already has one.
2. If EasyEDA model is missing, use the exact LCSC/JLC part page and datasheet.
3. If LCSC/JLC has only 2D data, use manufacturer or SnapMagic/Ultra Librarian/GrabCAD STEP and verify one known dimension.
4. If still uncertain, create a simple bounding-box model from measured dimensions.

## Parts And Sources

| Item | Exact search term | Current code | Critical enclosure dimensions | Preferred source |
|---|---|---|---|---|
| MX hot-swap socket | `Kailh CPG151101S11` / `CPG151101S11-16` | not bound in PCB; suggested `C2803348` or `C5156480` | bottom-side socket body about `10.90 x 5.89 mm`; local height marks `3.05 mm`, `1.60 mm`, and `4.00 mm`; PCB layout uses two `3.00 mm` switch-pin holes with `6.35 mm` spacing plus `2.55 x 2.50 mm` SMD pads | LCSC `C2803348` / `C5156480`, Kailh datasheet |
| MX switch body | `Cherry MX switch dimensions` / actual purchased switch model | not in PCB | plate cutout, stem center, switch top height under keycap | Cherry MX / Kailh switch datasheet; measure actual switch |
| Round keycap | actual purchased round arcade/MX keycap | not in PCB | outer diameter and underside skirt height; current layout envelope uses about `22.5 mm` | measure actual keycap |
| 5Pin joystick connector | `S5B-XH-A(LF)(SN)` | `C263757` | JST side-entry 5P: pitch `2.5 mm`; row length `A=10.0 mm`, body length `B=14.9 mm`; board footprint depth about `11.5 mm`; conservative body height `9.2 mm`; side projection mark `6.1 mm` | LCSC `C263757`, JST XH page, EasyEDA embedded 3D model |
| 12Pin FPC connector | `FPC-05F-12PH20` | `C2856799` | 12P, pitch `0.5 mm`; total body width `(12-1)*0.5+4.90 = 10.40 mm`; body depth `5.12 mm`; height `2.00 mm`; bottom contact; FFC thickness `0.30 mm` | LCSC/JLC `C2856799`; EasyEDA embedded 3D model |
| 12Pin FFC cable | `12P 0.5mm 5CM reverse FFC` | purchase item `C74676` candidate | 12P, pitch `0.5 mm`, length `5 cm`, reverse/opposite-side contact | LCSC `C74676`; buy same-side and reverse if orientation is uncertain |
| OLED module | `HS91L02W2C01` | `C5248081` | PCB/module `38 x 12 x 2.6 mm`; active display area `22.384 x 5.584 mm`; pixel pitch `0.175 x 0.175 mm`; I2C, SSD1306 | LCSC `C5248081`; exact datasheet; generic 0.91 inch SSD1306 STEP if exact model unavailable |
| RP2040-Zero | `Waveshare RP2040-Zero` | `C5350143` | official outline `18.00 x 23.50 mm`; pin pitch `2.54 mm`; corner radius `R1.00`; use official STEP for actual height; reserve at least `6 mm` below PCB for USB-C/module clearance until measured in CAD | Waveshare official STEP, Waveshare wiki, LCSC `C5350143` |
| Mounting hardware | `M3 standoff screw spacer` | not in PCB | final stack thickness + nut/washer clearance | choose after acrylic layer stack is fixed |

## Local Model And Datasheet Files

Copied source files are stored under `docs/component-models/`:

| Part | Local file |
|---|---|
| JST `S5B-XH-A(LF)(SN)` datasheet | `docs/component-models/datasheets/C263757_S5B-XH-A(LF)(SN).pdf` |
| XUNPU `FPC-05F-12PH20` datasheet | `docs/component-models/datasheets/C2856799_FPC-05F-12PH20.pdf` |
| HS `HS91L02W2C01` OLED datasheet | `docs/component-models/datasheets/C5248081_HS91L02W2C01.pdf` |
| Waveshare `RP2040-Zero` datasheet | `docs/component-models/datasheets/C5350143_RP2040-Zero.pdf` |
| Waveshare `RP2040-Zero` official STEP | `docs/component-models/step/RP2040_Zero.stp` |
| Kailh `CPG151101S11` datasheet | `docs/component-models/datasheets/C2803348_CPG151101S11.pdf` |
| Kailh `CPG151101S11-16` datasheet | `docs/component-models/datasheets/C5156480_CPG151101S11-16.pdf` |
| Rendered FPC dimension drawing | `docs/component-models/reference-images/fpc_page1.png` |
| Rendered JST XH dimension drawing | `docs/component-models/reference-images/jst_xh_page3.png` |
| Rendered Kailh socket profile drawing | `docs/component-models/reference-images/kailh_profile_dimensions.png` |
| Rendered Kailh socket PCB layout drawing | `docs/component-models/reference-images/kailh_recommended_pcb_layout.png` |
| Rendered RP2040-Zero outline drawing | `docs/component-models/reference-images/rp2040_zero-3.png` |

## Web References

- Kailh hot-swap socket:
  - `https://jlcpcb.com/partdetail/Kailh-CPG151101S11/C2803348`
  - `https://www.lcsc.com/product-detail/mechanical-keyboard-shaft_kailh-cpg151101s11-16_C5156480.html`
  - `https://www.kailh.com/en/Products/Ks/HPC/`
  - `https://www.kailh.com/product/Ms/rcb/CPG151101S11-16.pdf`
- JST 5Pin XH connector:
  - `https://www.lcsc.com/product-detail/C263757.html`
  - `https://item.szlcsc.com/254658.html`
  - `https://www.jst-mfg.com/product/detail_e.php?series=277`
  - `https://www.snapeda.com/parts/S5B-XH-A%28LF%29%28SN%29/JST/view-part/`
  - `https://www.3dcontentcentral.com/download-model.aspx?catalogid=171&id=1467322&partnumber=S5B-XH`
- XUNPU 12Pin FPC connector:
  - `https://www.lcsc.com/product-detail/C2856799.html`
  - `https://jlcpcb.com/partdetail/FPC-05F-12PH20/C2856799`
  - `https://www.lcsc.com/product-image/C2856799.html`
- 12Pin FFC cable:
  - `https://item.szlcsc.com/75798.html`
- OLED:
  - `https://www.lcsc.com/product-detail/C5248081.html`
  - `https://www.lcsc.com/product-detail/OLED-Displays-Modules_HS-HS91L02W2C01_C5248081.html`
  - `https://www.electronicaembajadores.com/datos/pdf1/lc/lcgr/lcgrol3.pdf`
  - `https://github.com/MichMich/KiCad-SSD1306_OLED-0.91-128x32`
  - `https://grabcad.com/library/128-x-32-oled-display-0-91-inch-i2c-1`
- RP2040-Zero:
  - `https://www.lcsc.com/product-detail/C5350143.html`
  - `https://www.waveshare.com/wiki/RP2040-Zero`
  - `https://files.waveshare.com/upload/4/4c/RP2040_Zero.pdf`
  - `https://www.snapeda.com/parts/RP2040-ZERO/Waveshare%20Electronics/view-part/`
  - `https://componentsearchengine.com/part-view/rp2040%20zero/Waveshare`
  - `https://grabcad.com/library/rp2040-zero-2`

## Enclosure Modeling Checklist

1. Download STEP or create bounding-box models for `CN1`, `J1/FPC1`, `OLED1`, `U1`, MX socket, MX switch, and keycap.
2. In FreeCAD, create two `100 x 100 mm` PCB plates and place components by the coordinates in `plan.md`.
3. Use actual side/layer:
   - `CN1`, `J1`, `FPC1`, `U1` are bottom-side components.
   - `OLED1` is top-side.
   - MX socket geometry affects bottom side; MX switch/keycap affects top side.
4. For every acrylic layer, check collision against component boxes and cable bend space.
5. Do not cut the acrylic from the old HXXH DXF directly. The old drawing is only a structural reference; current components and split-board positions are different.
