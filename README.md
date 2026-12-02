# Jarolift 433 MHz Smart Shutter Controller

Custom **80 × 80 × 20.5 mm** smart-home 6-button controller sized to match a standard German light switch frame, built around **6× Kailh Choc V1 (PG1350)** low-profile mechanical switches, a **Wemos/Lolin ESP32-S2 Mini**, and an **Ebyte E07-M1101D-SMA (TI CC1101 433 MHz)** transceiver on a **hobby-CNC millable 1-sided PCB**.

---

## Variants Included

| Variant | Antenna | USB-C Position | PCB Special Features | Directory |
| :--- | :--- | :--- | :--- | :--- |
| **1. External-SMA Wall Case** | External SMA-K exiting top (`+9.5 mm`, vertical drop-in stepped U-slot + closing tongue) | Bottom centered (`X = 0`) | `70 × 70 mm` B.Cu, native **5-pin Choc** (`18` NPTH holes), `22 × 7.5 mm` **2.4 GHz Wi-Fi copper-free window**, `49.1%` GND pour (`2,406 mm²`), `1` front wire bridge (`JP1`) | `cad/external-sma/`, `pcb/external-sma/` |
| **2. Internal-Antenna Wall Case** | Internal mini stubby (`≤ 36 mm`) tucked inside left bay behind a **solid top wall** | Bottom offset right (`X = +21.5 mm`) | Native **5-pin Choc** (`18` NPTH holes), `12 × 45 mm` **433 MHz PCB notch**, `22 × 8 mm` **2.4 GHz Wi-Fi copper-free rubout**, `51.7%` GND pour (`2,253 mm²`) | `cad/internal-antenna/`, `pcb/internal-antenna/` |
| **3. Modular 22° Desk Stand** | Compatible with **both** wall cases unchanged | Rear-mounted 5 V USB-C breakout (`5V/GND` routed through rear slot) | Reuses either PCB & wall case unchanged; hidden ballast bin + silicone foot dimples | `cad/desk-stand/` |

All variants share the common flush keycaps and bottom USB-C blanking plug in `cad/common/`.

---

## Bill of Materials (BOM)

- **1×** Wemos / Lolin **ESP32-S2 Mini V1.0.0** (`25.4 × 34.3 mm`, outer `2×1×8` pin headers)
- **1×** Ebyte **E07-M1101D-SMA** (TI CC1101 433 MHz DIP module, **strictly 3.3 V logic & supply!**)
- **1×** 433 MHz SMA-male antenna (external whip for Variant 1, or `28–35 mm` mini stubby for Variant 2)
- **6×** **Kailh Choc V1 (PG1350)** low-profile switches (**full 5-pin PCB-mount supported natively** — center `Ø 3.40 mm` boss + both `Ø 1.90 mm` stabilizer pins at `±5.50 mm`, no clipping required!)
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
| CC1101 SPI MISO | `CC_MISO` | `GPIO39` | `GPIO12` |
| CC1101 SPI MOSI | `CC_MOSI` | `GPIO18` | `GPIO7` |
| CC1101 SPI CSN | `CC_CSN` | `GPIO16` | `GPIO16` |
| CC1101 GDO0 | `CC_GDO0` | `GPIO9` | `GPIO9` |
| CC1101 GDO2 | `CC_GDO2` | `GPIO37` | `GPIO5` |
| Shutter 1 Up / Down | `SW1` / `SW4` | `GPIO33` / `GPIO35` | `GPIO37` / `GPIO18` |
| Shutter 2 Up / Down | `SW2` / `SW5` | `GPIO3` / `GPIO7` | `GPIO35` / `GPIO33` |
| Shutter 3 Up / Down | `SW3` / `SW6` | `GPIO12` / `GPIO11` | `GPIO39` / `GPIO3` |

---

## Hobby-CNC Milling Guide (Carbide Create CAM SVGs)

Both variants include **vector-only Carbide Create CAM SVGs** (`70 × 70 mm` 1:1 Back-Copper View, do not mirror — zero text, zero open paths, exact boolean-unioned closed outlines organized by router bit and depth):
- **External-SMA:** `pcb/external-sma/kailh_choc_pcb_routed_carbide.svg` (`26` copper loops, `44` small drills, `18` Choc NPTH holes, `70 × 70 mm` cutout)
- **Internal-Antenna:** `pcb/internal-antenna/kailh_choc_pcb_internal_carbide.svg` (`36` copper loops, `48` small drills, `18` Choc NPTH holes, `70 × 70 mm` notched cutout with `12 × 45 mm` 433 MHz bay)

### Toolpath Setup in Carbide Create
1. **`op1_vbit60_and_1_16_z0.15mm_copper_remove` (Red):** **Advanced VCarve**, `Max Depth = 0.15 mm`, `60°` V-bit + **Area Pocket Tool (`1/16"` endmill)** — mills all trace/pad/pour isolation channels, clears copper off all 18 Choc NPTH holes, AND clears the `22 × 7.5 mm` / `22 × 8 mm` 2.4 GHz Wi-Fi antenna window to bare FR4 (`0.000 mm²` copper).
2. **`op2_endmill_1_32_z1.70mm_drills_small` (Blue):** **Pocket**, `Max Depth = 1.70 mm`, `1/32"` (`0.794 mm`) endmill — bores all component & jumper drills (`Ø 0.95–1.30 mm`).
3. **`op3_endmill_1_16_z1.70mm_drills_choc` (Cyan):** **Pocket**, `Max Depth = 1.70 mm`, `1/16"` (`1.588 mm`) endmill — bores all **18×** Kailh Choc V1 5-pin NPTH holes (`6× Ø 3.40 mm` center bosses + `12× Ø 1.90 mm` side stabilizer pins).
4. **`op4_endmill_*_z1.70mm_board_cutout` (Green):** **Contour (Outside / Right + 4 tabs)**, `Max Depth = 1.70 mm`, `1/8"` (External-SMA) or `1/16"` (Internal-Antenna, crisp notch corner) endmill — cuts the outer perimeter (and the `12 × 45 mm` 433 MHz antenna notch on the internal variant).

---

## 3D Printing Guide (100% Support-Free PLA)

All STL meshes are manifold-verified and 3D CSG interference-checked (`0.0 mm³` overlap):
- **Wall Cases (`kailh_choc_case*.stl`):** Print **back-down** (`Z = 0` on bed), `0.2 mm` layer height, no supports.
- **Front-Plates (`kailh_choc_frontplate*.stl`):** Print **face-down** (`Z = 0` on bed), `0.2 mm` layer height (6 exact layers for the `1.2 mm` Choc clip floor), no supports.
- **Flush Keycaps (`kailh_choc_flat_keycap.stl` ×6):** Print **face-down** at `0.12–0.16 mm` layer height for crisp Choc stem legs.
- **USB-C Blanking Plug (`kailh_choc_usbc_plug.stl`):** Print flat face-down, `0.16–0.2 mm`, no supports.
- **22° Desk Stand (`kailh_choc_desk_stand.stl`):** Print **base-down**, `0.2 mm`, 3 perimeters, 15–20% infill, no supports.
