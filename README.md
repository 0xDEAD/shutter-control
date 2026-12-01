# Jarolift 433 MHz Smart Shutter Controller

Custom **80 × 80 × 20.5 mm** smart-home 6-button controller sized to match a standard German light switch frame, built around **6× Kailh Choc V1 (PG1350)** low-profile mechanical switches, a **Wemos/Lolin ESP32-S2 Mini**, and an **Ebyte E07-M1101D-SMA (TI CC1101 433 MHz)** transceiver on a **hobby-CNC millable 1-sided PCB**.

---

## Variants Included

| Variant | Antenna | USB-C Position | PCB Special Features | Directory |
| :--- | :--- | :--- | :--- | :--- |
| **1. External-SMA Wall Case** | External SMA-K exiting top (`+9.5 mm`, vertical drop-in stepped U-slot + closing tongue) | Bottom centered (`X = 0`) | `70 × 70 mm` B.Cu + `63.3%` GND pour (`3,102 mm²`), `1` front wire bridge (`JP1`) | `cad/external-sma/`, `pcb/external-sma/` |
| **2. Internal-Antenna Wall Case** | Internal mini stubby (`≤ 36 mm`) tucked inside left bay behind a **solid top wall** | Bottom offset right (`X = +21.5 mm`) | `12 × 45 mm` **433 MHz PCB notch**, `22 × 8 mm` **2.4 GHz Wi-Fi copper-free rubout**, `54.5%` GND pour (`2,378 mm²`) | `cad/internal-antenna/`, `pcb/internal-antenna/` |
| **3. Modular 22° Desk Stand** | Compatible with **both** wall cases unchanged | Rear-mounted 5 V USB-C breakout (`5V/GND` routed through rear slot) | Reuses either PCB & wall case unchanged; hidden ballast bin + silicone foot dimples | `cad/desk-stand/` |

All variants share the common flush keycaps and bottom USB-C blanking plug in `cad/common/`.

---

## Bill of Materials (BOM)

- **1×** Wemos / Lolin **ESP32-S2 Mini V1.0.0** (`25.4 × 34.3 mm`, outer `2×1×8` pin headers)
- **1×** Ebyte **E07-M1101D-SMA** (TI CC1101 433 MHz DIP module, **strictly 3.3 V logic & supply!**)
- **1×** 433 MHz SMA-male antenna (external whip for Variant 1, or `28–35 mm` mini stubby for Variant 2)
- **6×** **Kailh Choc V1 (PG1350)** low-profile switches (clip the 2 optional plastic side-stabilizer pegs on 5-pin switches)
- **1×** Optional `100 nF` ceramic decoupling capacitor (`C1`) across `3V3`/`GND` near E07
- **1×** `70 × 70 × 1.6 mm` single-sided FR4 copper-clad blank
- *(Optional for Desk Stand)* **1×** `10–16 mm` USB-C 5 V female breakout PCB (with `5.1 kΩ` CC resistors), 2× M2 screws, 4× `8–10 mm` stick-on silicone pads, M8/M10 nuts or washers for ballast

---

## Mechanical Z-Stack (20.5 mm Assembled)

| Z Range (from flat wall back) | Layer | Thickness |
| :--- | :--- | :--- |
| `0.0 – 2.0 mm` | Flat back wall (3M tape or 2× recessed wall screws) | `2.0 mm` |
| `2.0 – 12.5 mm` | Back module cavity (ESP32-S2 Mini + E07 on `2.54 mm` headers) | `10.5 mm` |
| `12.5 – 14.1 mm` | Custom 1-sided FR4 PCB (**copper on back side** at `Z = 12.5 mm`) | `1.6 mm` |
| `14.1 – 19.3 mm` | Kailh Choc V1 switch bodies | `5.2 mm` |
| `19.3 – 20.5 mm` | Front-plate recessed switch bay (`1.2 mm` clip floor; `3.0 mm` outer rim) | `1.2 mm` |

---

## GPIO Pin Assignments (100% Safe Outer 16 Pins)

Zero strapping pins (`GPIO0/45/46`), zero USB pins (`GPIO19/20`), and zero onboard LED (`GPIO15`) conflicts. All 6 buttons use `INPUT_PULLUP` (active-LOW to `GND`).

| Function | Net | External-SMA Variant | Internal-Antenna Variant |
| :--- | :--- | :--- | :--- |
| CC1101 SPI SCK | `CC_SCK` | `GPIO5` | `GPIO11` |
| CC1101 SPI MISO | `CC_MISO` | `GPIO33` | `GPIO12` |
| CC1101 SPI MOSI | `CC_MOSI` | `GPIO37` | `GPIO7` |
| CC1101 SPI CSN | `CC_CSN` | `GPIO39` | `GPIO16` |
| CC1101 GDO0 | `CC_GDO0` | `GPIO3` | `GPIO9` |
| CC1101 GDO2 | `CC_GDO2` | `GPIO35` | `GPIO5` |
| Shutter 1 Up / Down | `SW1` / `SW4` | `GPIO16` / `GPIO18` | `GPIO37` / `GPIO18` |
| Shutter 2 Up / Down | `SW2` / `SW5` | `GPIO9` / `GPIO7` | `GPIO35` / `GPIO33` |
| Shutter 3 Up / Down | `SW3` / `SW6` | `GPIO11` / `GPIO12` | `GPIO39` / `GPIO3` |

---

## Hobby-CNC Milling Guide

All routed SVGs are **1:1 mm Back-Copper (`B.Cu`) View** ready for direct CAM import (FlatCAM / Candle / Carbide Create) with `0` DRC violations:
- **Trace widths:** `0.65 mm` signals, `0.85 mm` power (`3V3`, `5V`, `GND`)
- **Clearances:** `≥ 0.50 mm` trace/pad, `0.75 mm` GND pour isolation, `0.65 mm` GND pad thermal-relief moats, `0` floating copper islands
- **Recommended Tooling:**
  1. **`60°` V-bit:** Isolation-mill `copper-gnd-pour-back` + `copper-traces-back` + `copper-pads-back` (2–3 passes to clear the `0.75 mm` isolation channels)
  2. **`1/32"` (`0.794 mm`) endmill:** Helical-bore all component/jumper drills (`Ø 0.95–1.20 mm`, `drills-1-32-endmill`)
  3. **`1/16"` (`1.588 mm`) or `1/8"` (`3.175 mm`) endmill:** Pocket out `wifi-copper-keepout-rubout` (`0.10–0.15 mm` deep to bare FR4), bore 6× `Ø 3.40 mm` Choc center posts (`drills-1-16-endmill`), and cut `board-outline` (including the `12 × 45 mm` 433 MHz notch on the internal variant)

---

## 3D Printing Guide (100% Support-Free PLA)

All STL meshes are manifold-verified and 3D CSG interference-checked (`0.0 mm³` overlap):
- **Wall Cases (`kailh_choc_case*.stl`):** Print **back-down** (`Z = 0` on bed), `0.2 mm` layer height, no supports.
- **Front-Plates (`kailh_choc_frontplate*.stl`):** Print **face-down** (`Z = 0` on bed), `0.2 mm` layer height (6 exact layers for the `1.2 mm` Choc clip floor), no supports.
- **Flush Keycaps (`kailh_choc_flat_keycap.stl` ×6):** Print **face-down** at `0.12–0.16 mm` layer height for crisp Choc stem legs.
- **USB-C Blanking Plug (`kailh_choc_usbc_plug.stl`):** Print flat face-down, `0.16–0.2 mm`, no supports.
- **22° Desk Stand (`kailh_choc_desk_stand.stl`):** Print **base-down**, `0.2 mm`, 3 perimeters, 15–20% infill, no supports.
