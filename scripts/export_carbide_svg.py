#!/usr/bin/env python3
"""
Generate Carbide Create-ready CAM SVGs for BOTH 1-Sided CNC PCB variants:
  1. External-SMA PCB     -> pcb/external-sma/kailh_choc_pcb_routed_carbide.svg
  2. Internal-Antenna PCB -> pcb/internal-antenna/kailh_choc_pcb_internal_carbide.svg

Unlike visualization SVGs (which draw traces as stroked centerlines), these files
contain ONLY exact closed vector regions to REMOVE, organized cleanly by
router bit and cut depth (zero text, zero silkscreen, zero open paths):

  1. op1_vbit60_and_1_16_z0.15mm_copper_remove  (Red)
       -> Carbide Create: Advanced VCarve | Max Depth = 0.15 mm
       -> V-Bit: 60 deg V-bit | Enable Area Pocket Tool: 1/16" endmill
       -> Contains exact boolean-unioned closed outlines of ALL traces, pads,
          and GND pour islands nested inside the 0.20 mm inset copper-clear
          frame (100% verified even-odd nesting + 0.000 mm² copper in Wi-Fi window!).
  2. op2_endmill_1_32_z1.70mm_drills_small      (Blue)
       -> Carbide Create: Pocket | Max Depth = 1.70 mm | Tool: 1/32" endmill
       -> Component & jumper through-holes (Ø 0.95 - 1.20 mm).
  3. op3_endmill_1_16_z1.70mm_drills_choc       (Cyan)
       -> Carbide Create: Pocket | Max Depth = 1.70 mm | Tool: 1/16" endmill
       -> 18x Kailh Choc V1 5-pin NPTH holes: 6x Ø3.40 mm center + 12x Ø1.90 mm stabilizers.
  4. op4_endmill_1_8_z1.70mm_board_cutout       (Green, External-SMA)
     op4_endmill_1_16_z1.70mm_board_cutout      (Green, Internal-Antenna notched)
       -> Carbide Create: Contour (Outside/Right + tabs) | Max Depth = 1.70 mm
       -> Exact board perimeter (70x70 mm rect, or 70x70 mm with 12x45 mm 433 MHz notch).

Coordinate System:
  - 1:1 mm Back-Copper View (Direct CNC Mill — DO NOT MIRROR!)
  - width="70mm" height="70mm" viewBox="0 0 70 70"
  - Stock origin (0, 0) = bottom-left of 70 x 70 mm FR4 blank in Carbide Create.
"""
import sys
from pathlib import Path
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

import build_internal_pcb as bi
import build_routed_pcb as br
import gnd_pour as gp


def to_cc(x_back, y_back):
    """Map Back-View centered mm ([-35,+35], +Y up) -> SVG mm ([0,70], +Y down)."""
    return (x_back + 35.0, 35.0 - y_back)


def ring_to_svg_path(coords):
    pts = [to_cc(x, y) for x, y in list(coords)[:-1]]
    return "M " + " L ".join(f"{x:.3f},{y:.3f}" for x, y in pts) + " Z"


def build_carbide_svg(
    mod,
    board_pts,
    out_path,
    title,
    op4_id="op4_endmill_1_8_z1.70mm_board_cutout",
    notch_box=None,
):
    board_full = Polygon(board_pts)
    # Inset copper-clear frame by 0.20 mm from outer/notch cutout so op1 & op4 never overlap
    clear_frame = board_full.buffer(-0.20, join_style=2)

    # 1. Exact boolean union of ALL copper to KEEP (traces + pads + GND pour)
    keep_parts = []
    for net, polys in mod.ROUTES.items():
        tw = mod.TRACE_PWR if net in ("GND", "3V3", "5V") else mod.TRACE_SIG
        for poly in polys:
            keep_parts.append(
                LineString(poly).buffer(tw / 2.0, cap_style=1, join_style=1, resolution=12)
            )
    for pid, (px, py, dd, pd, net) in mod.PADS.items():
        if pid == "E07_1_GND":
            keep_parts.append(box(px - pd / 2.0, py - pd / 2.0, px + pd / 2.0, py + pd / 2.0))
        else:
            keep_parts.append(Point(px, py).buffer(pd / 2.0, resolution=16))

    pour_polys, pour_m = gp.build_gnd_pour(
        board_pts,
        mod.ROUTES,
        mod.PADS,
        mod.NPTH_HOLES,
        wifi_ko=mod.WIFI_KO,
    )
    keep_parts.extend(pour_polys)

    copper_keep = unary_union(keep_parts).intersection(board_full)
    wx0, wx1, wy0, wy1 = mod.WIFI_KO
    wifi_cu_area = copper_keep.intersection(box(wx0, wy0, wx1, wy1)).area
    assert wifi_cu_area == 0.0, f"Copper found inside Wi-Fi window: {wifi_cu_area:.3f} mm²!"
    if notch_box is not None:
        notch_cu_area = copper_keep.intersection(notch_box).area
        assert notch_cu_area == 0.0, f"Copper found inside 433 MHz notch: {notch_cu_area:.3f} mm²!"
    for hn, hx, hy, hd in mod.NPTH_HOLES:
        npth_cu_area = copper_keep.intersection(Point(hx, hy).buffer(hd / 2.0)).area
        assert npth_cu_area == 0.0, f"Copper overlaps NPTH hole {hn}: {npth_cu_area:.3f} mm²!"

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

    # Spot-check even-odd parity on every pad, trace midpoint, NPTH hole, Wi-Fi center, and remove poly
    for pid, (px, py, dd, pd, net) in mod.PADS.items():
        pt = Point(px, py)
        cnt = sum(1 for lp in loops if lp.contains(pt))
        assert cnt % 2 == 0, f"Even-odd error: pad {pid} would be removed (cnt={cnt})!"
    for net, polys in mod.ROUTES.items():
        for poly in polys:
            for i in range(len(poly) - 1):
                mx = 0.5 * (poly[i][0] + poly[i + 1][0])
                my = 0.5 * (poly[i][1] + poly[i + 1][1])
                pt = Point(mx, my)
                cnt = sum(1 for lp in loops if lp.contains(pt))
                assert cnt % 2 == 0, f"Even-odd error: trace {net} would be removed (cnt={cnt})!"
    for hn, hx, hy, hd in mod.NPTH_HOLES:
        cnt = sum(1 for lp in loops if lp.contains(Point(hx, hy)))
        assert cnt % 2 == 1, f"Even-odd error: NPTH hole {hn} not cleared in op1 (cnt={cnt})!"
    wifi_center = Point(0.5 * (wx0 + wx1), 0.5 * (wy0 + wy1))
    wifi_cnt = sum(1 for lp in loops if lp.contains(wifi_center))
    assert wifi_cnt % 2 == 1, f"Even-odd error: Wi-Fi window center not milled (cnt={wifi_cnt})!"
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
    L.append(f"  <title>{title}</title>")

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
    for pid, (px, py, dd, pd, net) in mod.PADS.items():
        cx, cy = to_cc(px, py)
        L.append(f'    <circle cx="{cx:.3f}" cy="{cy:.3f}" r="{dd / 2.0:.3f}"/>')
    L.append("  </g>")

    # Op 3: Kailh Choc V1 center post NPTHs (1/16" endmill, Pocket, Z = 1.70 mm)
    L.append(
        '  <g id="op3_endmill_1_16_z1.70mm_drills_choc" fill="none" stroke="#06b6d4" stroke-width="0.12">'
    )
    for hn, hx, hy, hd in mod.NPTH_HOLES:
        cx, cy = to_cc(hx, hy)
        L.append(f'    <circle cx="{cx:.3f}" cy="{cy:.3f}" r="{hd / 2.0:.3f}"/>')
    L.append("  </g>")

    # Op 4: Board perimeter cutout (Outside Contour + tabs, Z = 1.70 mm)
    L.append(
        f'  <g id="{op4_id}" fill="none" stroke="#22c55e" stroke-width="0.15">'
    )
    if len(board_pts) == 4:
        L.append('    <rect x="0.000" y="0.000" width="70.000" height="70.000"/>')
    else:
        L.append(f'    <path d="{ring_to_svg_path(board_full.exterior.coords)}"/>')
    L.append("  </g>")
    L.append("</svg>")

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(L) + "\n", encoding="utf-8")
    cutout_desc = "70x70 rect" if len(board_pts) == 4 else "70x70 notched (12x45mm 433MHz cutout)"
    print(
        f"CAM SVG PASS: {out_path} | op1={loop_count} closed loops "
        f"({len(rem_polys)} remove regions, {loop_count - len(rem_polys)} merged trace/pad/pour outlines, "
        f"remove area={copper_remove_s.area:.1f} mm², keep area={copper_keep.area:.1f} mm², Wi-Fi Cu=0.000 mm²) | "
        f"op2={len(mod.PADS)} drills | op3={len(mod.NPTH_HOLES)} Choc holes | op4={cutout_desc}"
    )
    return rem_polys, copper_keep


if __name__ == "__main__":
    # 1. External-SMA Variant
    ext_svg = REPO_DIR / "pcb/external-sma/kailh_choc_pcb_routed_carbide.svg"
    build_carbide_svg(
        br,
        [(-35, -35), (35, -35), (35, 35), (-35, 35)],
        ext_svg,
        "External-SMA 1-Sided CNC PCB — Carbide Create CAM (Areas to Remove per Bit &amp; Depth)",
        op4_id="op4_endmill_1_8_z1.70mm_board_cutout",
    )
    Path("/home/antigravity/kailh_choc_pcb_routed_carbide.svg").write_text(
        ext_svg.read_text(encoding="utf-8"), encoding="utf-8"
    )

    # 2. Internal-Antenna Variant (12 x 45 mm 433 MHz PCB Notch + 22 x 8 mm Wi-Fi Copper Rubout)
    int_svg = REPO_DIR / "pcb/internal-antenna/kailh_choc_pcb_internal_carbide.svg"
    int_board_pts = [
        (-35, -35),
        (35, -35),
        (35, bi.NOTCH_Y),
        (bi.NOTCH_X, bi.NOTCH_Y),
        (bi.NOTCH_X, 35),
        (-35, 35),
    ]
    build_carbide_svg(
        bi,
        int_board_pts,
        int_svg,
        "Internal-Antenna 1-Sided CNC PCB — Carbide Create CAM (Notched + Wi-Fi Clear, Areas to Remove per Bit &amp; Depth)",
        op4_id="op4_endmill_1_16_z1.70mm_board_cutout",
        notch_box=box(bi.NOTCH_X, bi.NOTCH_Y, 35.0, 35.0),
    )
    Path("/home/antigravity/kailh_choc_pcb_internal_carbide.svg").write_text(
        int_svg.read_text(encoding="utf-8"), encoding="utf-8"
    )

