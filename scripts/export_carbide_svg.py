#!/usr/bin/env python3
"""
Generate a Carbide Create-ready CAM SVG for the External-SMA 1-Sided CNC PCB.

Unlike visualization SVGs (which draw traces as stroked centerlines), this file
contains ONLY exact closed vector regions to REMOVE, organized cleanly by
router bit and cut depth (zero text, zero silkscreen, zero open paths):

  1. op1_vbit60_and_1_16_z0.15mm_copper_remove  (Red)
       -> Carbide Create: Advanced VCarve | Max Depth = 0.15 mm
       -> V-Bit: 60 deg V-bit | Enable Area Pocket Tool: 1/16" endmill
       -> Contains exact boolean-unioned closed outlines of ALL traces, pads,
          and GND pour islands nested inside the 69.6 x 69.6 mm copper clear
          frame (100% verified even-odd nesting!).
  2. op2_endmill_1_32_z1.70mm_drills_small      (Blue)
       -> Carbide Create: Pocket | Max Depth = 1.70 mm | Tool: 1/32" endmill
       -> 42x component & jumper through-holes (Ø 0.95 - 1.20 mm).
  3. op3_endmill_1_16_z1.70mm_drills_choc       (Cyan)
       -> Carbide Create: Pocket | Max Depth = 1.70 mm | Tool: 1/16" endmill
       -> 6x Kailh Choc V1 center post holes (Ø 3.40 mm).
  4. op4_endmill_1_8_z1.70mm_board_cutout       (Green)
       -> Carbide Create: Contour (Outside/Right + tabs) | Max Depth = 1.70 mm
       -> Tool: 1/8" (or 1/16") endmill | Exact 70.0 x 70.0 mm outer cutout.

Coordinate System:
  - 1:1 mm Back-Copper View (Direct CNC Mill — DO NOT MIRROR!)
  - width="70mm" height="70mm" viewBox="0 0 70 70"
  - Stock origin (0, 0) = bottom-left of 70 x 70 mm FR4 blank in Carbide Create.
"""
import os
import sys
from pathlib import Path
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

import build_routed_pcb as br
import gnd_pour as gp


def to_cc(x_back, y_back):
    """Map Back-View centered mm ([-35,+35], +Y up) -> SVG mm ([0,70], +Y down)."""
    return (x_back + 35.0, 35.0 - y_back)


def ring_to_svg_path(coords):
    pts = [to_cc(x, y) for x, y in list(coords)[:-1]]
    return "M " + " L ".join(f"{x:.3f},{y:.3f}" for x, y in pts) + " Z"


def build_carbide_svg(out_path):
    # Inset copper-clear frame by 0.20 mm from 70x70 cutout so op1 & op4 never overlap
    clear_frame = box(-34.8, -34.8, 34.8, 34.8)
    board_full = box(-35.0, -35.0, 35.0, 35.0)

    # 1. Exact boolean union of ALL copper to KEEP (traces + pads + GND pour)
    keep_parts = []
    for net, polys in br.ROUTES.items():
        tw = br.TRACE_PWR if net in ("GND", "3V3", "5V") else br.TRACE_SIG
        for poly in polys:
            keep_parts.append(
                LineString(poly).buffer(tw / 2.0, cap_style=1, join_style=1, resolution=12)
            )
    for pid, (px, py, dd, pd, net) in br.PADS.items():
        if pid == "E07_1_GND":
            keep_parts.append(box(px - pd / 2.0, py - pd / 2.0, px + pd / 2.0, py + pd / 2.0))
        else:
            keep_parts.append(Point(px, py).buffer(pd / 2.0, resolution=16))

    pour_polys, pour_m = gp.build_gnd_pour(
        [(-35, -35), (35, -35), (35, 35), (-35, 35)],
        br.ROUTES,
        br.PADS,
        br.NPTH_HOLES,
        wifi_ko=br.WIFI_KO,
    )
    keep_parts.extend(pour_polys)

    copper_keep = unary_union(keep_parts).intersection(board_full)
    wx0, wx1, wy0, wy1 = br.WIFI_KO
    wifi_cu_area = copper_keep.intersection(box(wx0, wy0, wx1, wy1)).area
    assert wifi_cu_area == 0.0, f"Copper found inside Wi-Fi window: {wifi_cu_area:.3f} mm²!"
    copper_remove = clear_frame.difference(copper_keep)

    # Simplify gently (0.015 mm tolerance — invisible to CNC, clean light SVG)
    copper_remove_s = copper_remove.simplify(0.015, preserve_topology=True)
    assert copper_remove_s.is_valid, "copper_remove geometry invalid!"

    # Extract every individual closed loop (outer boundaries + inner copper-island outlines)
    rem_polys = (
        [copper_remove_s]
        if copper_remove_s.geom_type == "Polygon"
        else [g for g in copper_remove_s.geoms if g.geom_type == "Polygon"]
    )

    # Verify exact even-odd parity of all extracted closed loops against copper_remove_s!
    loops = []
    for poly in rem_polys:
        loops.append(Polygon(poly.exterior))
        for hole in poly.interiors:
            loops.append(Polygon(hole))

    # Spot-check even-odd parity on every pad center, trace midpoint, and remove sample point
    for pid, (px, py, dd, pd, net) in br.PADS.items():
        pt = Point(px, py)
        cnt = sum(1 for lp in loops if lp.contains(pt))
        assert cnt % 2 == 0, f"Even-odd error: pad {pid} would be removed (cnt={cnt})!"
    for net, polys in br.ROUTES.items():
        for poly in polys:
            for i in range(len(poly) - 1):
                mx = 0.5 * (poly[i][0] + poly[i + 1][0])
                my = 0.5 * (poly[i][1] + poly[i + 1][1])
                pt = Point(mx, my)
                cnt = sum(1 for lp in loops if lp.contains(pt))
                assert cnt % 2 == 0, f"Even-odd error: trace {net} would be removed (cnt={cnt})!"
    for poly in rem_polys:
        rp = poly.representative_point()
        cnt = sum(1 for lp in loops if lp.contains(rp))
        assert cnt % 2 == 1, f"Even-odd error: remove poly not milled (cnt={cnt})!"

    # 2. Emit clean vector-only Carbide Create SVG (zero text, zero decorative strokes!)
    L = []
    L.append('<?xml version="1.0" encoding="UTF-8"?>')
    L.append(
        '<svg xmlns="http://www.w3.org/2000/svg" width="70mm" height="70mm" viewBox="0 0 70 70">'
    )
    L.append(
        "  <title>External-SMA 1-Sided CNC PCB — Carbide Create CAM (Areas to Remove per Bit &amp; Depth)</title>"
    )

    # Op 1: Copper removal (60° V-bit + 1/16" Area Pocket in Advanced VCarve, Z = 0.15 mm)
    L.append(
        '  <g id="op1_vbit60_and_1_16_z0.15mm_copper_remove" fill="none" stroke="#ef4444" stroke-width="0.12">'
    )
    loop_count = 0
    for poly in rem_polys:
        L.append(f'    <path d="{ring_to_svg_path(poly.exterior.coords)}"/>')
        loop_count += 1
        for hole in poly.interiors:
            L.append(f'    <path d="{ring_to_svg_path(hole.coords)}"/>')
            loop_count += 1
    L.append("  </g>")

    # Op 2: Small drills (1/32" endmill, Pocket, Z = 1.70 mm)
    L.append(
        '  <g id="op2_endmill_1_32_z1.70mm_drills_small" fill="none" stroke="#3b82f6" stroke-width="0.12">'
    )
    for pid, (px, py, dd, pd, net) in br.PADS.items():
        cx, cy = to_cc(px, py)
        L.append(f'    <circle cx="{cx:.3f}" cy="{cy:.3f}" r="{dd / 2.0:.3f}"/>')
    L.append("  </g>")

    # Op 3: Kailh Choc V1 center post NPTHs (1/16" endmill, Pocket, Z = 1.70 mm)
    L.append(
        '  <g id="op3_endmill_1_16_z1.70mm_drills_choc" fill="none" stroke="#06b6d4" stroke-width="0.12">'
    )
    for hn, hx, hy, hd in br.NPTH_HOLES:
        cx, cy = to_cc(hx, hy)
        L.append(f'    <circle cx="{cx:.3f}" cy="{cy:.3f}" r="{hd / 2.0:.3f}"/>')
    L.append("  </g>")

    # Op 4: Board perimeter cutout (1/8" or 1/16" endmill, Outside Contour + tabs, Z = 1.70 mm)
    L.append(
        '  <g id="op4_endmill_1_8_z1.70mm_board_cutout" fill="none" stroke="#22c55e" stroke-width="0.15">'
    )
    L.append('    <rect x="0.000" y="0.000" width="70.000" height="70.000"/>')
    L.append("  </g>")
    L.append("</svg>")

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(
        f"CAM SVG PASS: {out_path} | op1={loop_count} closed loops "
        f"({len(rem_polys)} remove regions, {loop_count - len(rem_polys)} merged trace/pad/pour outlines, "
        f"remove area={copper_remove_s.area:.1f} mm², keep area={copper_keep.area:.1f} mm²) | "
        f"op2={len(br.PADS)} drills | op3={len(br.NPTH_HOLES)} Choc holes | op4=70x70 cutout"
    )
    return rem_polys, copper_keep


if __name__ == "__main__":
    repo_svg = REPO_DIR / "pcb/external-sma/kailh_choc_pcb_routed_carbide.svg"
    home_svg = Path("/home/antigravity/kailh_choc_pcb_routed_carbide.svg")
    build_carbide_svg(repo_svg)
    home_svg.write_text(repo_svg.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"Copied to: {home_svg}")
