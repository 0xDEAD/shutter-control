#!/usr/bin/env python3
"""
DRC-verified single-sided hobby-CNC PCB router + SVG generator (Fix A).
Generates:
  1. pcb/external-sma/kailh_choc_pcb_routed.svg (1:1 mm CNC Back-Copper View)
  2. pcb/external-sma/kailh_choc_schematic.svg  (Clean Electrical Schematic)
"""
import math

TRACE_SIG = 0.65
TRACE_PWR = 0.85
MIN_CLEAR_CU = 0.50
MIN_CLEAR_NPTH = 0.60

SW_BACK = {
    "SW1": ( 19.0,  9.5),  # Front Top-Left  (Shutter 1 Up)
    "SW2": (  0.0,  9.5),  # Front Top-Mid   (Shutter 2 Up)
    "SW3": (-19.0,  9.5),  # Front Top-Right (Shutter 3 Up)
    "SW4": ( 19.0, -9.5),  # Front Bot-Left  (Shutter 1 Down)
    "SW5": (  0.0, -9.5),  # Front Bot-Mid   (Shutter 2 Down)
    "SW6": (-19.0, -9.5),  # Front Bot-Right (Shutter 3 Down)
}
NPTH_HOLES = [(f"{k}_PEG", x, y, 3.40) for k, (x, y) in SW_BACK.items()]

E07_PINS = {
    "E07_1_GND":  (-13.31, 10.60, "GND"),
    "E07_2_VCC":  (-13.31, 13.14, "3V3"),
    "E07_3_GDO0": (-10.77, 10.60, "CC_GDO0"),
    "E07_4_CSN":  (-10.77, 13.14, "CC_CSN"),
    "E07_5_SCK":  ( -8.23, 10.60, "CC_SCK"),
    "E07_6_MOSI": ( -8.23, 13.14, "CC_MOSI"),
    "E07_7_MISO": ( -5.69, 10.60, "CC_MISO"),
    "E07_8_GDO2": ( -5.69, 13.14, "CC_GDO2"),
}

# Verified Wemos / Lolin S2 Mini V1.0.0 outer 16-pin assignment
S2_LEFT = [
    ("S2_3V3",    "3V3"),
    ("S2_GPIO12", "SW6"),      # Front Bot-Right (Shutter 3 Down)
    ("S2_GPIO11", "SW3"),      # Front Top-Right (Shutter 3 Up)
    ("S2_GPIO9",  "SW2"),      # Front Top-Mid   (Shutter 2 Up)
    ("S2_GPIO7",  "SW5"),      # Front Bot-Mid   (Shutter 2 Down)
    ("S2_GPIO5",  "CC_SCK"),   # CC1101 SPI SCK
    ("S2_GPIO3",  "CC_GDO0"),  # CC1101 GDO0 (TX/RX data)
    ("S2_EN",     "NC_EN"),
]
S2_RIGHT = [
    ("S2_VBUS",   "5V"),
    ("S2_GND",    "GND"),
    ("S2_GPIO16", "SW1"),      # Front Top-Left  (Shutter 1 Up)
    ("S2_GPIO18", "SW4"),      # Front Bot-Left  (Shutter 1 Down)
    ("S2_GPIO33", "CC_MISO"),  # CC1101 SPI MISO
    ("S2_GPIO35", "CC_GDO2"),  # CC1101 GDO2 (RX/IRQ)
    ("S2_GPIO37", "CC_MOSI"),  # CC1101 SPI MOSI
    ("S2_GPIO39", "CC_CSN"),   # CC1101 SPI CSN
]

PADS = {}
for i, (nm, net) in enumerate(S2_LEFT):
    PADS[nm] = (-11.43, round(-35.5 + 8.26 + i * 2.54, 3), 0.95, 1.75, net)
for i, (nm, net) in enumerate(S2_RIGHT):
    PADS[nm] = ( 11.43, round(-35.5 + 8.26 + i * 2.54, 3), 0.95, 1.75, net)
for nm, (x, y, net) in E07_PINS.items():
    PADS[nm] = (x, y, 0.95, 1.75, net)

SW_PIN_NETS = {
    "SW1": ("GND", "SW1"),
    "SW2": ("GND", "SW2"),
    "SW3": ("SW3", "GND"),
    "SW4": ("GND", "SW4"),
    "SW5": ("GND", "SW5"),
    "SW6": ("SW6", "GND"),
}
for sw, (cx, cy) in SW_BACK.items():
    n1, n2 = SW_PIN_NETS[sw]
    PADS[f"{sw}_1"] = (cx, cy - 5.9, 1.20, 2.20, n1)
    PADS[f"{sw}_2"] = (cx - 5.0, cy - 3.8, 1.20, 2.20, n2)

PADS["PWR_5V"]  = (16.5, -28.00, 1.00, 2.40, "5V")
PADS["PWR_GND"] = (16.5, -24.50, 1.00, 2.40, "GND")
PADS["JP1_L"]   = (-13.0, 0.0, 1.00, 2.20, "GND")
PADS["JP1_R"]   = (  0.0, 0.0, 1.00, 2.20, "GND")
PADS["C1_VCC"]  = (-16.5, 18.08, 0.95, 2.00, "3V3")
PADS["C1_GND"]  = (-16.5, 13.00, 0.95, 2.00, "GND")

def P(nm):
    return (PADS[nm][0], PADS[nm][1])

ROUTES = {
    "3V3": [
        [P("E07_2_VCC"), (-13.31, 18.08), P("C1_VCC"), (-29.5, 18.08), (-31.5, 16.08), (-31.5, -27.24), P("S2_3V3")],
    ],
    "5V": [
        [P("S2_VBUS"), (14.5, -27.24), (15.26, -28.00), P("PWR_5V")],
    ],
    "CC_CSN": [
        [P("E07_4_CSN"), (-10.77, 19.6), (-9.2, 21.1), (7.6, 21.1), (9.1, 19.6), (9.1, -9.46), P("S2_GPIO39")],
    ],
    "CC_MOSI": [
        [P("E07_6_MOSI"), (-8.23, 18.0), (-6.8, 19.4), (6.1, 19.4), (7.5, 18.0), (7.5, -12.00), P("S2_GPIO37")],
    ],
    "CC_GDO2": [
        [P("E07_8_GDO2"), (-5.69, 16.4), (-4.4, 17.7), (4.6, 17.7), (5.9, 16.4), (5.9, -14.54), P("S2_GPIO35")],
    ],
    "CC_MISO": [
        [P("E07_7_MISO"), (-3.4, 10.60), (-3.4, 14.8), (-2.2, 16.0), (3.1, 16.0), (4.3, 14.8), (4.3, -17.08), P("S2_GPIO33")],
    ],
    "CC_GDO0": [
        [P("E07_3_GDO0"), (-10.77, 7.0), (-9.7, 5.9), (-9.7, -12.00), P("S2_GPIO3")],
    ],
    "CC_SCK": [
        [P("E07_5_SCK"), (-8.23, 7.0), (-8.1, 6.8), (-8.1, -14.54), P("S2_GPIO5")],
    ],
    "SW5": [
        [P("SW5_2"), (-6.5, -14.8), (-6.5, -17.08), P("S2_GPIO7")],
    ],
    "SW2": [
        [P("SW2_2"), (-5.0, 2.5), (-3.0, 0.5), (-3.0, -18.5), (-4.12, -19.62), P("S2_GPIO9")],
    ],
    "SW4": [
        [P("SW4_2"), (14.0, -19.0), (13.38, -19.62), P("S2_GPIO18")],
    ],
    "SW1": [
        [P("SW1_2"), (14.0, -7.5), (16.4, -9.9), (16.4, -20.8), (15.04, -22.16), P("S2_GPIO16")],
    ],
    "SW3": [
        [P("SW3_1"), (-19.0, -3.0), (-15.2, -6.8), (-15.2, -22.16), P("S2_GPIO11")],
    ],
    "SW6": [
        [P("SW6_1"), (-19.0, -24.70), P("S2_GPIO12")],
    ],
    "GND": [
        # Left GND: exit straight left at Y=10.60 to clear E07_2_VCC cleanly!
        [P("E07_1_GND"), (-16.5, 10.60), P("C1_GND"), (-23.0, 13.00), (-24.0, 12.00), P("SW3_2"), P("SW6_2")],
        [P("E07_1_GND"), (-13.31, 4.0), (-13.0, 3.7), P("JP1_L")],
        # Center GND spine (X = +2.85 clears SW5_PEG by +0.73 mm and CC_MISO by +0.70 mm!)
        [P("SW2_1"), P("JP1_R"), (0.0, -2.5), (2.85, -5.35), (2.85, -12.55), P("SW5_1"), (0.0, -23.2), (1.5, -24.70), P("S2_GND")],
        # Right GND
        [P("S2_GND"), (14.5, -24.70), (14.7, -24.50), P("PWR_GND"), (19.0, -24.50), P("SW4_1"), (22.2, -15.4), (22.2, 3.6), P("SW1_1")],
    ],
}

def dist_pt_seg(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    c1 = vx * wx + vy * wy
    if c1 <= 0: return math.hypot(px - ax, py - ay)
    c2 = vx * vx + vy * vy
    if c2 <= c1: return math.hypot(px - bx, py - by)
    t = c1 / c2
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))

def seg_seg_dist(ax, ay, bx, by, cx, cy, dx, dy):
    def ccw(p1x, p1y, p2x, p2y, p3x, p3y):
        return (p3y - p1y) * (p2x - p1x) - (p2y - p1y) * (p3x - p1x)
    d1, d2 = ccw(ax, ay, bx, by, cx, cy), ccw(ax, ay, bx, by, dx, dy)
    d3, d4 = ccw(cx, cy, dx, dy, ax, ay), ccw(cx, cy, dx, dy, bx, by)
    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return 0.0
    return min(
        dist_pt_seg(ax, ay, cx, cy, dx, dy), dist_pt_seg(bx, by, cx, cy, dx, dy),
        dist_pt_seg(cx, cy, ax, ay, bx, by), dist_pt_seg(dx, dy, ax, ay, bx, by),
    )

def verify_all():
    segs = []
    for net, polys in ROUTES.items():
        tw = TRACE_PWR if net in ("GND", "3V3", "5V") else TRACE_SIG
        for poly in polys:
            for i in range(len(poly) - 1):
                segs.append((net, tw, poly[i][0], poly[i][1], poly[i+1][0], poly[i+1][1]))
    viols = []
    mt2t = mt2p = mt2h = mp2p = 999.0
    for n1, w1, ax, ay, bx, by in segs:
        for (px, py) in ((ax, ay), (bx, by)):
            if abs(px) + w1/2 > 34.0 or abs(py) + w1/2 > 34.0:
                viols.append(f"EDGE {n1}: ({px:.1f},{py:.1f})")
    for i in range(len(segs)):
        n1, w1, ax, ay, bx, by = segs[i]
        for j in range(i + 1, len(segs)):
            n2, w2, cx, cy, dx, dy = segs[j]
            if n1 == n2: continue
            d = seg_seg_dist(ax, ay, bx, by, cx, cy, dx, dy) - (w1 + w2) / 2.0
            mt2t = min(mt2t, d)
            if d < MIN_CLEAR_CU: viols.append(f"T2T {n1}<->{n2}: {d:.2f}mm")
    for n1, w1, ax, ay, bx, by in segs:
        for pid, (px, py, dd, pd, pnet) in PADS.items():
            if pnet == n1: continue
            d = dist_pt_seg(px, py, ax, ay, bx, by) - (w1 + pd) / 2.0
            mt2p = min(mt2p, d)
            if d < MIN_CLEAR_CU: viols.append(f"T2P {n1}<->{pid}({pnet}): {d:.2f}mm")
    for n1, w1, ax, ay, bx, by in segs:
        for hn, hx, hy, hd in NPTH_HOLES:
            d = dist_pt_seg(hx, hy, ax, ay, bx, by) - (w1 + hd) / 2.0
            mt2h = min(mt2h, d)
            if d < MIN_CLEAR_NPTH: viols.append(f"T2H {n1}<->{hn}: {d:.2f}mm")
    pitems = list(PADS.items())
    for i in range(len(pitems)):
        k1, (x1, y1, _, p1, n1) = pitems[i]
        for j in range(i + 1, len(pitems)):
            k2, (x2, y2, _, p2, n2) = pitems[j]
            if n1 == n2: continue
            d = math.hypot(x1 - x2, y1 - y2) - (p1 + p2) / 2.0
            mp2p = min(mp2p, d)
            if d < MIN_CLEAR_CU: viols.append(f"P2P {k1}({n1})<->{k2}({n2}): {d:.2f}mm")

    # Graph connectivity check
    adj = {k: set() for k in PADS}
    adj["JP1_L"].add("JP1_R"); adj["JP1_R"].add("JP1_L")
    for net, polys in ROUTES.items():
        poly_pads = []
        for poly in polys:
            ps = set()
            for pid, (px, py, _, _, pnet) in PADS.items():
                if pnet != net: continue
                for i in range(len(poly) - 1):
                    if dist_pt_seg(px, py, poly[i][0], poly[i][1], poly[i+1][0], poly[i+1][1]) < 0.05:
                        ps.add(pid)
            poly_pads.append(ps)
        for i in range(len(polys)):
            for a in poly_pads[i]:
                for b in poly_pads[i]:
                    if a != b: adj[a].add(b)
            for j in range(i + 1, len(polys)):
                touch = any(
                    seg_seg_dist(polys[i][ii][0], polys[i][ii][1], polys[i][ii+1][0], polys[i][ii+1][1],
                                 polys[j][jj][0], polys[j][jj][1], polys[j][jj+1][0], polys[j][jj+1][1]) < 0.05
                    for ii in range(len(polys[i])-1) for jj in range(len(polys[j])-1)
                )
                if touch:
                    for a in poly_pads[i]:
                        for b in poly_pads[j]:
                            adj[a].add(b); adj[b].add(a)

    net_groups = {}
    for pid, (_, _, _, _, net) in PADS.items():
        if net.startswith("NC"): continue
        net_groups.setdefault(net, []).append(pid)
    unconn = []
    for net, pids in net_groups.items():
        seen, stack = set(), [pids[0]]
        while stack:
            u = stack.pop()
            if u in seen: continue
            seen.add(u)
            for v in adj[u]:
                if PADS[v][4] == net and v not in seen: stack.append(v)
        if len(seen) != len(pids):
            unconn.append((net, set(pids) - seen))

    print(f"DRC PASS CHECK: T2T={mt2t:.2f}mm | T2P={mt2p:.2f}mm | T2H={mt2h:.2f}mm | P2P={mp2p:.2f}mm")
    print(f"Violations ({len(viols)}):", viols)
    print(f"Unconnected ({len(unconn)}):", unconn)
    assert len(viols) == 0 and len(unconn) == 0, "DRC FAILED!"
    return mt2t, mt2p, mt2h, mp2p

# ============================================================================
# 4. Generate 1:1 mm CNC-Ready Routed PCB SVG (BACK COPPER VIEW — Direct CAM!)
# ============================================================================
def write_routed_svg(path, drc_stats):
    mt2t, mt2p, mt2h, mp2p = drc_stats
    L = []
    L.append('<?xml version="1.0" encoding="UTF-8"?>')
    L.append('<svg xmlns="http://www.w3.org/2000/svg" width="92mm" height="106mm" viewBox="-46 -52 92 106">')
    L.append('  <title>Jarolift 6-Button 1-Sided CNC PCB (Routed · Back Copper View · Direct CAM)</title>')
    L.append('  <rect x="-46" y="-52" width="92" height="106" fill="#0f172a"/>')

    # Case reference
    L.append('  <g id="case-ref">')
    L.append('    <rect x="-40" y="-40" width="80" height="80" rx="3" fill="none" stroke="#475569" stroke-width="0.28" stroke-dasharray="1.5,1"/>')
    L.append('    <rect x="-14.5" y="-40.5" width="10.0" height="3.3" fill="#eab308" fill-opacity="0.18" stroke="#eab308" stroke-width="0.22"/>')
    L.append('    <rect x="-6.75" y="37.2" width="13.5" height="3.3" fill="#94a3b8" fill-opacity="0.18" stroke="#94a3b8" stroke-width="0.22"/>')
    L.append('    <rect x="-7" y="-6.5" width="14" height="9" rx="4.5" fill="none" stroke="#64748b" stroke-width="0.22" stroke-dasharray="1,0.8"/>')
    L.append('  </g>')

    # Board substrate
    L.append('  <g id="board-outline">')
    L.append('    <rect x="-35" y="-35" width="70" height="70" fill="#1b2a1e" stroke="#4ade80" stroke-width="0.35"/>')
    L.append('  </g>')

    # Module & Switch Ref outlines (BACK VIEW)
    L.append('  <g id="component-ref">')
    for sw, (cx, cy) in SW_BACK.items():
        L.append(f'    <rect x="{cx-7.5:.2f}" y="{-cy-7.5:.2f}" width="15" height="15" fill="none" stroke="#38bdf8" stroke-width="0.2" stroke-opacity="0.45"/>')
        L.append(f'    <text x="{cx-6.6:.2f}" y="{-cy-5.2:.2f}" font-family="monospace" font-size="1.8" fill="#7dd3fc" opacity="0.75">{sw}</text>')
    # E07 @ X_back = -9.5, Y = +9.0..+37.0 (svg_y = -37.0..-9.0)
    L.append('    <rect x="-17.0" y="-37.0" width="15.0" height="28.0" fill="#f59e0b" fill-opacity="0.08" stroke="#f59e0b" stroke-width="0.25" stroke-dasharray="1.2,0.6"/>')
    L.append('    <rect x="-12.68" y="-46.6" width="6.36" height="9.6" fill="#eab308" fill-opacity="0.45" stroke="#fde047" stroke-width="0.22"/>')
    L.append('    <text x="-9.5" y="-26.5" text-anchor="middle" font-family="monospace" font-size="1.8" fill="#fcd34d">E07-M1101D</text>')
    L.append('    <text x="-9.5" y="-24.1" text-anchor="middle" font-family="monospace" font-size="1.5" fill="#fcd34d">(Chip Side Up)</text>')
    # S2 Mini @ X_back = 0, Y = -35.5..-1.2 (svg_y = 1.2..35.5)
    L.append('    <rect x="-12.7" y="1.2" width="25.4" height="34.3" fill="#f59e0b" fill-opacity="0.06" stroke="#f59e0b" stroke-width="0.25" stroke-dasharray="1.2,0.6"/>')
    L.append('    <rect x="-4.5" y="29.0" width="9.0" height="7.5" rx="0.8" fill="#cbd5e1" fill-opacity="0.3" stroke="#e2e8f0" stroke-width="0.22"/>')
    # C1 100nF outline
    L.append('    <rect x="-18.0" y="-19.2" width="3.0" height="7.3" rx="0.8" fill="none" stroke="#a78bfa" stroke-width="0.22" stroke-dasharray="0.6,0.4"/>')
    L.append('    <text x="-19.0" y="-15.0" text-anchor="end" font-family="monospace" font-size="1.5" fill="#c4b5fd">C1 100nF</text>')
    L.append('  </g>')

    # Copper traces on BACK layer (color-coded by function; all live on same B.Cu layer!)
    def net_color(net):
        if net == "3V3": return "#ef4444"
        if net == "5V": return "#f97316"
        if net == "GND": return "#22c55e"
        if net.startswith("CC_"): return "#f59e0b"
        return "#38bdf8"

    # DRC-Verified Back-Copper GND Pour (0.75 mm isolation, thermal moats, 0 floating islands, Wi-Fi antenna KO!)
    import gnd_pour as gp
    board_pts = [(-35, -35), (35, -35), (35, 35), (-35, 35)]
    pour_polys, pour_m = gp.build_gnd_pour(board_pts, ROUTES, PADS, NPTH_HOLES, wifi_ko=(-11.0, 11.0, -7.5, 0.5))
    pour_paths = gp.polygons_to_svg_paths(pour_polys)
    print(f"GND Pour (external-SMA): {pour_m['area_mm2']:.1f} mm² ({pour_m['area_pct']:.1f}%), {pour_m['islands_kept']} GND zones, 0 floating, min Cu gap={pour_m['min_cu_gap']:.2f}mm")

    L.append('  <g id="copper-gnd-pour-back" fill="#22c55e" fill-opacity="0.26" fill-rule="evenodd" stroke="#22c55e" stroke-width="0.18" stroke-opacity="0.72">')
    for d_str in pour_paths:
        L.append(f'    <path d="{d_str}"/>')
    L.append('  </g>')

    L.append('  <g id="copper-traces-back" fill="none" stroke-linecap="round" stroke-linejoin="round">')
    for net, polys in ROUTES.items():
        tw = TRACE_PWR if net in ("GND", "3V3", "5V") else TRACE_SIG
        col = net_color(net)
        for poly in polys:
            pts = " ".join(f"{x:.3f},{-y:.3f}" for x, y in poly)
            L.append(f'    <polyline data-net="{net}" points="{pts}" stroke="{col}" stroke-width="{tw:.2f}"/>')
    L.append('  </g>')

    # Front-side single straight wire bridge JP1 (non-copper front side!)
    L.append('  <g id="front-wire-bridge-jp1">')
    x1, y1 = P("JP1_L"); x2, y2 = P("JP1_R")
    L.append(f'    <line x1="{x1:.2f}" y1="{-y1:.2f}" x2="{x2:.2f}" y2="{-y2:.2f}" stroke="#e2e8f0" stroke-width="0.55" stroke-dasharray="1.2,0.8"/>')
    L.append(f'    <text x="{(x1+x2)/2:.2f}" y="{-y1-1.3:.2f}" text-anchor="middle" font-family="monospace" font-size="1.5" fill="#e2e8f0">JP1 (Front GND Wire)</text>')
    L.append('  </g>')

    # Copper pads on BACK layer
    L.append('  <g id="copper-pads-back">')
    for pid, (x, y, dd, pd, net) in PADS.items():
        col = "#94a3b8" if net.startswith("NC") else net_color(net)
        if pid == "E07_1_GND":
            # Square Pin 1 marker!
            L.append(f'    <rect x="{x-pd/2:.3f}" y="{-y-pd/2:.3f}" width="{pd:.3f}" height="{pd:.3f}" fill="{col}" stroke="#fef08a" stroke-width="0.16"/>')
        else:
            L.append(f'    <circle cx="{x:.3f}" cy="{-y:.3f}" r="{pd/2:.3f}" fill="{col}" stroke="#f8fafc" stroke-width="0.12"/>')
    L.append('  </g>')

    # CNC Drills: 1/32" endmill (Ø0.95-1.20 mm)
    L.append('  <g id="drills-1-32-endmill">')
    for pid, (x, y, dd, pd, net) in PADS.items():
        L.append(f'    <circle cx="{x:.3f}" cy="{-y:.3f}" r="{dd/2:.3f}" fill="#0f172a"/>')
    L.append('  </g>')

    # CNC Drills: 1/16" or 1/8" endmill (Ø3.40 mm Choc center posts)
    L.append('  <g id="drills-1-16-endmill">')
    for hn, hx, hy, hd in NPTH_HOLES:
        L.append(f'    <circle cx="{hx:.3f}" cy="{-hy:.3f}" r="{hd/2:.3f}" fill="#0f172a" stroke="#38bdf8" stroke-width="0.22"/>')
    L.append('  </g>')

    # Pin labels & CNC legend
    L.append('  <g id="annotations" font-family="monospace">')
    L.append('    <text x="0" y="-48.2" text-anchor="middle" font-size="2.2" font-weight="bold" fill="#f8fafc">70×70 mm Routed 1-Sided CNC PCB (BACK COPPER VIEW — Ready to Mill)</text>')
    L.append('    <text x="-9.5" y="-42.0" text-anchor="middle" font-size="1.7" fill="#fef08a">SMA</text>')
    L.append('    <text x="0" y="39.4" text-anchor="middle" font-size="1.7" fill="#e2e8f0">USB-C</text>')
    L.append('    <text x="19.0" y="28.5" font-size="1.5" fill="#fb923c">+5V</text>')
    L.append('    <text x="19.0" y="25.0" font-size="1.5" fill="#4ade80">GND</text>')
    L.append('    <text x="-13.31" y="-8.4" text-anchor="middle" font-size="1.3" fill="#4ade80">1:GND</text>')
    L.append(f'    <text x="-43" y="44.2" font-size="1.75" fill="#94a3b8">DRC PASS (0 viols):  Min Cu-Cu = {min(mt2t,mt2p):.2f}mm  |  Min Cu-NPTH = {mt2h:.2f}mm  |  Traces: 0.65 / 0.85mm</text>')
    L.append('    <text x="-43" y="47.2" font-size="1.75" fill="#94a3b8">Tools: 60° V-bit (isol) · 1/32" endmill (42 drills) · 1/16" or 1/8" (6× Ø3.4mm + 70×70 outline)</text>')
    L.append('    <text x="-43" y="50.2" font-size="1.70" fill="#cbd5e1">Colors (all on B.Cu): ■3V3  ■5V  ■GND  ■CC1101 SPI/GDO  ■Buttons SW1-6  - - JP1 Front Wire</text>')
    L.append('  </g>')
    L.append('</svg>')

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"Wrote routed PCB SVG: {path}")

# ============================================================================
# 5. Generate Clean Electrical Schematic SVG
# ============================================================================
def write_schematic_svg(path):
    L = []
    L.append('<?xml version="1.0" encoding="UTF-8"?>')
    L.append('<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="680" viewBox="0 0 1040 680">')
    L.append('  <title>Jarolift 6-Button Shutter Controller — Electrical Schematic (ESP32-S2 Mini + E07-M1101D-SMA)</title>')
    L.append('  <rect width="1040" height="680" fill="#0f172a"/>')
    L.append('  <style>')
    L.append('    .title { font: bold 18px ui-monospace, monospace; fill: #f8fafc; }')
    L.append('    .sub   { font: 12px ui-monospace, monospace; fill: #94a3b8; }')
    L.append('    .blk   { fill: #1e293b; stroke: #475569; stroke-width: 2; rx: 6; }')
    L.append('    .hdr   { font: bold 13px ui-monospace, monospace; fill: #f8fafc; }')
    L.append('    .pin   { font: 11px ui-monospace, monospace; fill: #cbd5e1; }')
    L.append('    .net   { font: bold 11px ui-monospace, monospace; }')
    L.append('    .w_sig { stroke: #f59e0b; stroke-width: 2; fill: none; }')
    L.append('    .w_btn { stroke: #38bdf8; stroke-width: 2; fill: none; }')
    L.append('    .w_3v3 { stroke: #ef4444; stroke-width: 2.5; fill: none; }')
    L.append('    .w_5v  { stroke: #f97316; stroke-width: 2.5; fill: none; }')
    L.append('    .w_gnd { stroke: #22c55e; stroke-width: 2.5; fill: none; }')
    L.append('  </style>')

    L.append('  <text x="30" y="34" class="title">Jarolift 433 MHz Smart Shutter Controller — Electrical Schematic</text>')
    L.append('  <text x="30" y="54" class="sub">Wemos/Lolin ESP32-S2 Mini (Outer 16 Pins) · Ebyte E07-M1101D-SMA (3.3V Only!) · 6× Kailh Choc V1 (Active-Low Internal Pull-Up)</text>')

    # --- U1: Wemos ESP32-S2 Mini (Center) ---
    L.append('  <rect x="360" y="95" width="260" height="390" class="blk"/>')
    L.append('  <text x="490" y="122" text-anchor="middle" class="hdr">U1: Wemos ESP32-S2 Mini</text>')
    L.append('  <text x="490" y="139" text-anchor="middle" class="sub">Outer 2×1×8 Rows (J2 &amp; J3)</text>')

    u1_left = [
        ("EN",     "NC",      "#64748b"),
        ("GPIO3",  "CC_GDO0", "#f59e0b"),
        ("GPIO5",  "CC_SCK",  "#f59e0b"),
        ("GPIO7",  "SW5",     "#38bdf8"),
        ("GPIO9",  "SW2",     "#38bdf8"),
        ("GPIO11", "SW3",     "#38bdf8"),
        ("GPIO12", "SW6",     "#38bdf8"),
        ("3V3",    "3V3",     "#ef4444"),
    ]
    u1_right = [
        ("GPIO39", "CC_CSN",  "#f59e0b"),
        ("GPIO37", "CC_MOSI", "#f59e0b"),
        ("GPIO35", "CC_GDO2", "#f59e0b"),
        ("GPIO33", "CC_MISO", "#f59e0b"),
        ("GPIO18", "SW4",     "#38bdf8"),
        ("GPIO16", "SW1",     "#38bdf8"),
        ("GND",    "GND",     "#22c55e"),
        ("VBUS",   "5V",      "#f97316"),
    ]
    for i, (plbl, nlbl, col) in enumerate(u1_left):
        y = 175 + i * 38
        L.append(f'  <circle cx="360" cy="{y}" r="4.5" fill="{col}"/>')
        L.append(f'  <text x="372" y="{y+4}" class="pin">{plbl}</text>')
        L.append(f'  <line x1="360" y1="{y}" x2="310" y2="{y}" stroke="{col}" stroke-width="2"/>')
        L.append(f'  <text x="304" y="{y+4}" text-anchor="end" class="net" fill="{col}">{nlbl}</text>')
    for i, (plbl, nlbl, col) in enumerate(u1_right):
        y = 175 + i * 38
        L.append(f'  <circle cx="620" cy="{y}" r="4.5" fill="{col}"/>')
        L.append(f'  <text x="608" y="{y+4}" text-anchor="end" class="pin">{plbl}</text>')
        L.append(f'  <line x1="620" y1="{y}" x2="670" y2="{y}" stroke="{col}" stroke-width="2"/>')
        L.append(f'  <text x="676" y="{y+4}" class="net" fill="{col}">{nlbl}</text>')

    # --- U2: Ebyte E07-M1101D-SMA (Left) ---
    L.append('  <rect x="35" y="95" width="205" height="310" class="blk"/>')
    L.append('  <text x="137" y="122" text-anchor="middle" class="hdr">U2: E07-M1101D-SMA</text>')
    L.append('  <text x="137" y="139" text-anchor="middle" class="sub">TI CC1101 · 433 MHz · 3.3V</text>')
    e07_sch = [
        ("1: GND",  "GND",     "#22c55e"),
        ("2: VCC",  "3V3",     "#ef4444"),
        ("3: GDO0", "CC_GDO0", "#f59e0b"),
        ("4: CSN",  "CC_CSN",  "#f59e0b"),
        ("5: SCK",  "CC_SCK",  "#f59e0b"),
        ("6: MOSI", "CC_MOSI", "#f59e0b"),
        ("7: MISO", "CC_MISO", "#f59e0b"),
        ("8: GDO2", "CC_GDO2", "#f59e0b"),
    ]
    for i, (plbl, nlbl, col) in enumerate(e07_sch):
        y = 170 + i * 28
        L.append(f'  <circle cx="240" cy="{y}" r="4" fill="{col}"/>')
        L.append(f'  <text x="228" y="{y+4}" text-anchor="end" class="pin">{plbl}</text>')
        L.append(f'  <line x1="240" y1="{y}" x2="262" y2="{y}" stroke="{col}" stroke-width="2"/>')
        L.append(f'  <text x="268" y="{y+4}" class="net" fill="{col}">{nlbl}</text>')
    # Antenna symbol on top of U2
    L.append('  <line x1="137" y1="95" x2="137" y2="70" stroke="#fde047" stroke-width="2"/>')
    L.append('  <polyline points="127,70 137,82 147,70" fill="none" stroke="#fde047" stroke-width="2"/>')
    L.append('  <text x="155" y="80" class="net" fill="#fde047">433 MHz SMA-K</text>')

    # C1 100nF Decoupling Cap below U2
    L.append('  <rect x="35" y="425" width="205" height="60" class="blk"/>')
    L.append('  <text x="137" y="447" text-anchor="middle" class="hdr">C1: 100 nF Ceramic</text>')
    L.append('  <text x="137" y="468" text-anchor="middle" class="sub">Across 3V3 &amp; GND near U2 (5.08mm)</text>')

    # --- SW1..SW6 Bank (Right) ---
    L.append('  <rect x="755" y="95" width="255" height="390" class="blk"/>')
    L.append('  <text x="882" y="122" text-anchor="middle" class="hdr">SW1–SW6: Kailh Choc V1</text>')
    L.append('  <text x="882" y="139" text-anchor="middle" class="sub">Active-Low (Internal 45k Pull-Up)</text>')
    sw_list = [
        ("SW1 (Top-Left)",  "GPIO16"),
        ("SW2 (Top-Mid)",   "GPIO9"),
        ("SW3 (Top-Right)", "GPIO11"),
        ("SW4 (Bot-Left)",  "GPIO18"),
        ("SW5 (Bot-Mid)",   "GPIO7"),
        ("SW6 (Bot-Right)", "GPIO12"),
    ]
    # Common GND rail inside switch box
    L.append('  <line x1="975" y1="168" x2="975" y2="445" class="w_gnd"/>')
    L.append('  <text x="975" y="464" text-anchor="middle" class="net" fill="#22c55e">GND</text>')
    for i, (slbl, gpio) in enumerate(sw_list):
        y = 175 + i * 50
        L.append(f'  <circle cx="755" cy="{y}" r="4" fill="#38bdf8"/>')
        L.append(f'  <line x1="755" y1="{y}" x2="880" y2="{y}" class="w_btn"/>')
        L.append(f'  <circle cx="880" cy="{y}" r="3" fill="#38bdf8"/>')
        L.append(f'  <line x1="880" y1="{y}" x2="916" y2="{y-10}" stroke="#f8fafc" stroke-width="2"/>')
        L.append(f'  <circle cx="920" cy="{y}" r="3" fill="#22c55e"/>')
        L.append(f'  <line x1="920" y1="{y}" x2="975" y2="{y}" class="w_gnd"/>')
        L.append(f'  <text x="766" y="{y-7}" class="pin">{slbl} → {gpio}</text>')

    # --- J1 Rear Power & Notes Box (Bottom) ---
    L.append('  <rect x="35" y="510" width="975" height="145" class="blk"/>')
    L.append('  <text x="55" y="536" class="hdr">Power, Firmware &amp; Build Notes</text>')
    L.append('  <text x="55" y="560" class="pin">• Power (J1): Either USB-C on U1 OR solder 5V + GND wires through the rear wall slot to PWR_5V (VBUS) &amp; PWR_GND pads.</text>')
    L.append('  <text x="55" y="582" class="pin">• CC1101 SPI (ESPHome / Arduino): SCK=GPIO5, MISO=GPIO33, MOSI=GPIO37, CSN=GPIO39, GDO0=GPIO3, GDO2=GPIO35 (all 3.3V logic!).</text>')
    L.append('  <text x="55" y="604" class="pin">• Buttons (INPUT_PULLUP, active LOW): SW1=GPIO16, SW2=GPIO9, SW3=GPIO11, SW4=GPIO18, SW5=GPIO7, SW6=GPIO12 (30–50 ms debounce).</text>')
    L.append('  <text x="55" y="626" class="pin">• Safe GPIOs: Zero strapping pins (GPIO0/45/46 untouched), zero USB pins (19/20), zero onboard LED (15). Single front GND bridge: JP1.</text>')
    L.append('</svg>')

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"Wrote schematic SVG: {path}")

if __name__ == "__main__":
    stats = verify_all()
    write_routed_svg("pcb/external-sma/kailh_choc_pcb_routed.svg", stats)
    write_schematic_svg("pcb/external-sma/kailh_choc_schematic.svg")
