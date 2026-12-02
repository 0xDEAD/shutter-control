#!/usr/bin/env python3
"""
DRC-verified single-sided hobby-CNC PCB router + SVG generator for the
INTERNAL-ANTENNA SIDE-BY-SIDE VARIANT:
  - CC1101 (E07-M1101D-SMA) on LEFT  (X_front = -29.0 / X_back = +29.0, Y = -29.0..-1.0)
    with a 12 x 45 mm PCB cutout notch behind the internal stubby 433 MHz antenna
    (fits up to ~36 mm mini stubby SMA antenna completely inside the solid-top case!).
  - ESP32-S2 Mini on RIGHT (X_front = +21.5 / X_back = -21.5, Y = -35.5..-1.2,
    USB-C offset at X_front = +21.5, outer 16 pins only!)
    with a 22 x 8 mm COPPER-FREE RF RUBOUT ZONE behind the 2.4 GHz Wi-Fi antenna!
  - 6x Kailh Choc V1 switches (0 deg, 3-hole plate-mount)

Outputs:
  1. pcb/internal-antenna/kailh_choc_pcb_internal.svg       (1:1 mm CNC Back-Copper View)
  2. pcb/internal-antenna/kailh_choc_schematic_internal.svg (Clean Electrical Schematic)
"""
import math

TRACE_SIG = 0.65
TRACE_PWR = 0.85
MIN_CLEAR_CU = 0.50
MIN_CLEAR_NPTH = 0.60
MIN_CLEAR_EDGE = 0.70

# ============================================================================
# 1. Exact Pad, Keep-Out, and NPTH Coordinates in BACK VIEW (Direct CNC Mill)
#    X_back = -X_front, Y_back = +Y_front (+Y = Top, -Y = Bottom/USB-C)
# ============================================================================
S2_X = -21.5       # Front +21.5 mm -> Back -21.5 mm
E07_X = 29.0       # Front -29.0 mm -> Back +29.0 mm
E07_Y_BOT = -29.0  # E07 body Y = -29.0..-1.0 -> 38.2 mm headroom (fits <= 36 mm stubby!)

# PCB 433 MHz Antenna Notch (Back View: removes X_back in [+23.0, +35.0], Y in [-10.0, +35.0])
NOTCH_X = 23.0
NOTCH_Y = -10.0

# 2.4 GHz ESP32-S2 Wi-Fi Antenna Copper-Free Rubout Zone (Back View: 22.0 x 8.0 mm)
# Covers entire S2 Mini top meander antenna band (Y = -7.2..-1.2 mm) with margin.
WIFI_KO = (-32.5, -10.5, -7.5, 0.5)  # (x0, x1, y0, y1)

SW_BACK = {
    "SW1": ( 19.0,  9.5),  # Front Top-Left  (Shutter 1 Up)
    "SW2": (  0.0,  9.5),  # Front Top-Mid   (Shutter 2 Up)
    "SW3": (-19.0,  9.5),  # Front Top-Right (Shutter 3 Up)
    "SW4": ( 19.0, -9.5),  # Front Bot-Left  (Shutter 1 Down)
    "SW5": (  0.0, -9.5),  # Front Bot-Mid   (Shutter 2 Down)
    "SW6": (-19.0, -9.5),  # Front Bot-Right (Shutter 3 Down)
}
# Vertical switch orientations (90 deg CCW or 270 deg CW in Front View — 180 deg apart so
# ALL 6 keycap stems align identically vertically, fit existing 14x14 mm front-plate cutouts,
# and keep ALL 18 switch NPTH holes >= 3.05 mm inside the solid PCB away from the 433 MHz notch!)
SW_ROT_DEG = {
    "SW1":  90,
    "SW2":  90,
    "SW3":  90,
    "SW4":  90,
    "SW5": 270,
    "SW6":  90,
}

def choc_back_offset(xf, yf, rot_deg):
    """Map Front-View (+X right, +Y up) Choc V1 feature -> Back-View (-X_rot, +Y_rot)."""
    rad = math.radians(rot_deg)
    xr = xf * math.cos(rad) - yf * math.sin(rad)
    yr = xf * math.sin(rad) + yf * math.cos(rad)
    return (round(-xr, 3), round(yr, 3))

# All 18 switch NPTH holes: 6x Ø3.40 mm center boss + 12x Ø1.90 mm side stabilizer pins (±5.50 mm)
NPTH_HOLES = []
for k, (cx, cy) in SW_BACK.items():
    rot = SW_ROT_DEG[k]
    NPTH_HOLES.append((f"{k}_PEG", cx, cy, 3.40))
    s1 = choc_back_offset(-5.5, 0.0, rot)
    s2 = choc_back_offset( 5.5, 0.0, rot)
    NPTH_HOLES.append((f"{k}_STAB1", round(cx + s1[0], 3), round(cy + s1[1], 3), 1.90))
    NPTH_HOLES.append((f"{k}_STAB2", round(cx + s2[0], 3), round(cy + s2[1], 3), 1.90))

# E07-M1101D-SMA in BACK VIEW (chip-side up, SMA pointing +Y, X_back = +29.0)
E07_PINS = {
    "E07_1_GND":  (E07_X - 3.81, E07_Y_BOT + 1.60, "GND"),      # (+25.19, -27.40)
    "E07_2_VCC":  (E07_X - 3.81, E07_Y_BOT + 4.14, "3V3"),      # (+25.19, -24.86)
    "E07_3_GDO0": (E07_X - 1.27, E07_Y_BOT + 1.60, "CC_GDO0"),  # (+27.73, -27.40)
    "E07_4_CSN":  (E07_X - 1.27, E07_Y_BOT + 4.14, "CC_CSN"),   # (+27.73, -24.86)
    "E07_5_SCK":  (E07_X + 1.27, E07_Y_BOT + 1.60, "CC_SCK"),   # (+30.27, -27.40)
    "E07_6_MOSI": (E07_X + 1.27, E07_Y_BOT + 4.14, "CC_MOSI"),  # (+30.27, -24.86)
    "E07_7_MISO": (E07_X + 3.81, E07_Y_BOT + 1.60, "CC_MISO"),  # (+32.81, -27.40)
    "E07_8_GDO2": (E07_X + 3.81, E07_Y_BOT + 4.14, "CC_GDO2"),  # (+32.81, -24.86)
}

# Verified Kailh Choc V1 (PG1350) Front-View electrical pins: Pin1=(0, -5.9), Pin2=(-5.0, -3.8)
SW_PIN_NETS = {
    "SW1": ("SW1", "GND"),  #  90 deg -> P1=(+13.1,+9.5)=SW1,  P2=(+15.2, +4.5)=GND
    "SW2": ("SW2", "GND"),  #  90 deg -> P1=( -5.9,+9.5)=SW2,  P2=( -3.8, +4.5)=GND
    "SW3": ("GND", "SW3"),  #  90 deg -> P1=(-24.9,+9.5)=GND,  P2=(-22.8, +4.5)=SW3
    "SW4": ("SW4", "GND"),  #  90 deg -> P1=(+13.1,-9.5)=SW4,  P2=(+15.2,-14.5)=GND
    "SW5": ("GND", "SW5"),  # 270 deg -> P1=( +5.9,-9.5)=GND,  P2=( +3.8, -4.5)=SW5
    "SW6": ("SW6", "GND"),  #  90 deg -> P1=(-24.9,-9.5)=SW6,  P2=(-22.8,-14.5)=GND
}

# Verified Wemos / Lolin S2 Mini V1.0.0 outer 16-pin assignment (100% safe GPIOs!)
S2_LEFT = [
    ("S2_3V3",    "3V3"),      # -27.24
    ("S2_GPIO12", "CC_MISO"),  # -24.70
    ("S2_GPIO11", "CC_SCK"),   # -22.16
    ("S2_GPIO9",  "CC_GDO0"),  # -19.62
    ("S2_GPIO7",  "CC_MOSI"),  # -17.08  (via front wire JP3)
    ("S2_GPIO5",  "CC_GDO2"),  # -14.54  (via front wire JP2)
    ("S2_GPIO3",  "SW6"),      # -12.00  (direct inside S2 body!)
    ("S2_EN",     "NC_EN"),    #  -9.46
]
S2_RIGHT = [
    ("S2_VBUS",   "5V"),       # -27.24
    ("S2_GND",    "GND"),      # -24.70
    ("S2_GPIO16", "CC_CSN"),   # -22.16  (direct!)
    ("S2_GPIO18", "SW4"),      # -19.62  (direct!)
    ("S2_GPIO33", "SW5"),      # -17.08  (direct!)
    ("S2_GPIO35", "SW2"),      # -14.54  (direct!)
    ("S2_GPIO37", "SW1"),      # -12.00  (direct!)
    ("S2_GPIO39", "SW3"),      #  -9.46  (direct!)
]

PADS = {}
for i, (nm, net) in enumerate(S2_LEFT):
    PADS[nm] = (round(S2_X - 11.43, 3), round(-35.5 + 8.26 + i * 2.54, 3), 0.95, 1.75, net)
for i, (nm, net) in enumerate(S2_RIGHT):
    PADS[nm] = (round(S2_X + 11.43, 3), round(-35.5 + 8.26 + i * 2.54, 3), 0.95, 1.75, net)
for nm, (x, y, net) in E07_PINS.items():
    PADS[nm] = (x, y, 0.95, 1.75, net)
for sw, (cx, cy) in SW_BACK.items():
    n1, n2 = SW_PIN_NETS[sw]
    rot = SW_ROT_DEG[sw]
    p1 = choc_back_offset( 0.0, -5.9, rot)
    p2 = choc_back_offset(-5.0, -3.8, rot)
    PADS[f"{sw}_1"] = (round(cx + p1[0], 3), round(cy + p1[1], 3), 1.30, 2.25, n1)
    PADS[f"{sw}_2"] = (round(cx + p2[0], 3), round(cy + p2[1], 3), 1.30, 2.25, n2)

# Rear 5V / GND pads near open center-bottom right beside S2_VBUS & S2_GND
PADS["PWR_5V"]  = (-5.5, -26.80, 1.00, 2.20, "5V")
PADS["PWR_GND"] = (-1.5, -24.70, 1.00, 2.20, "GND")

# Optional 100 nF ceramic decoupling cap (2.54 mm radial pitch) right beside E07 VCC & GND
PADS["C1_VCC"]  = (22.2, -24.86, 0.95, 1.85, "3V3")
PADS["C1_GND"]  = (22.2, -27.40, 0.95, 1.85, "GND")

# 4 neat straight front-side wire bridges (all outside switches, Wi-Fi KO, and 433 MHz notch!)
#   JP1: 3V3 vertical hop over bottom GND + 3 SPI lanes (X=+17.5, bare FR4 below SW4)
#   JP2: CC_GDO2 horizontal hop over S2_J3 (Y=-18.3, bare FR4 below SW5/SW6)
#   JP3: CC_MOSI horizontal hop over S2_J3 (Y=-20.8, bare FR4 below SW5/SW6)
#   JP4: GND vertical hop over CC_GDO2/MOSI/CSN (X=+9.5, in the 4 mm gap between SW4 & SW5!)
PADS["JP1_T"] = ( 17.5, -24.86, 1.00, 2.00, "3V3")
PADS["JP1_B"] = ( 17.5, -33.40, 1.00, 2.00, "3V3")
PADS["JP2_R"] = (  4.0, -18.30, 1.00, 2.00, "CC_GDO2")
PADS["JP2_L"] = (-15.0, -18.30, 1.00, 2.00, "CC_GDO2")
PADS["JP3_R"] = (  4.0, -20.80, 1.00, 2.00, "CC_MOSI")
PADS["JP3_L"] = (-15.0, -20.80, 1.00, 2.00, "CC_MOSI")
PADS["JP4_T"] = (  9.5, -14.50, 1.00, 2.00, "GND")
PADS["JP4_B"] = (  9.5, -24.70, 1.00, 2.00, "GND")

JUMPERS = [
    ("JP1", "JP1_T", "JP1_B", "3V3"),
    ("JP2", "JP2_R", "JP2_L", "CC_GDO2"),
    ("JP3", "JP3_R", "JP3_L", "CC_MOSI"),
    ("JP4", "JP4_T", "JP4_B", "GND"),
]

def P(nm):
    return (PADS[nm][0], PADS[nm][1])

# ============================================================================
# 2. Clean 45-Degree Octilinear Routes (Back Copper Layer Only)
# ============================================================================
ROUTES = {
    # Power rails (0.85 mm wide)
    "5V": [
        [P("S2_VBUS"), (-6.8, -27.24), (-6.36, -26.80), P("PWR_5V")],
    ],
    "3V3": [
        [P("E07_2_VCC"), P("C1_VCC"), P("JP1_T")],
        [P("JP1_B"), (-31.8, -33.40), (-32.93, -32.27), P("S2_3V3")],
    ],
    "GND": [
        # Bottom GND bus: S2_GND -> PWR_GND -> JP4_B -> drop to Y=-27.40 -> C1_GND -> E07_1_GND
        [P("S2_GND"), P("PWR_GND"), P("JP4_B"), (12.8, -24.70), (15.5, -27.40), P("C1_GND"), P("E07_1_GND")],
        # Switch bank GND tree (connected via JP4): SW5_1 -> JP4_T -> SW4_2 -> X=+15.2 -> SW1_2
        [P("SW5_1"), (5.9, -13.0), (7.4, -14.5), P("JP4_T"), P("SW4_2"), P("SW1_2")],
        # SW2_2 -> Y=+1.8 (below SW2_STAB1!) -> SW1_2
        [P("SW2_2"), (-3.8, 2.8), (-2.8, 1.8), (12.5, 1.8), P("SW1_2")],
        # Top GND ring: SW1_2 -> Y=+1.8 (below SW1_STAB1!) -> X=+21.80 -> Y=+20.2 -> X=-24.9 -> SW3_1
        [P("SW1_2"), (15.2, 1.8), (20.6, 1.8), (21.80, 3.0), (21.80, 19.0), (20.60, 20.2), (-23.7, 20.2), (-24.9, 19.0), P("SW3_1")],
        # SW6_2 GND jogs cleanly at Y=-12.6 (between SW6_PEG & SW6_STAB1!) -> X=-12.35 straight into S2_GND!
        [P("SW6_2"), (-20.9, -12.6), (-12.35, -12.6), (-12.35, -24.70), P("S2_GND")],
    ],

    # CC1101 Bottom Highway (3 parallel lanes below E07 Row 1 & S2_VBUS; miter-staggered cleanly past C1_GND & JP1_B!)
    "CC_MISO": [
        [P("E07_7_MISO"), (32.81, -31.95), (19.65, -31.95), (19.15, -31.45), (15.65, -31.45), (15.15, -31.95), (-29.8, -31.95), (-30.8, -30.95), (-30.8, -25.8), (-31.87, -24.70), P("S2_GPIO12")],
    ],
    "CC_SCK": [
        [P("E07_5_SCK"), (30.27, -30.65), (20.20, -30.65), (19.70, -30.15), (15.10, -30.15), (14.60, -30.65), (-28.3, -30.65), (-29.3, -29.65), (-29.3, -23.3), (-30.44, -22.16), P("S2_GPIO11")],
    ],
    "CC_GDO0": [
        [P("E07_3_GDO0"), (27.73, -29.35), (20.75, -29.35), (20.25, -28.85), (14.55, -28.85), (14.05, -29.35), (-26.8, -29.35), (-27.8, -28.35), (-27.8, -20.7), (-28.88, -19.62), P("S2_GPIO9")],
    ],

    # CC1101 Inner Row (CSN direct to J3; MOSI & GDO2 via JP3 & JP2 to J2!)
    "CC_CSN": [
        [P("E07_4_CSN"), (27.73, -22.40), (27.2, -22.90), (24.0, -22.90), (23.5, -22.40), (14.0, -22.40), (13.7, -22.70), (-4.0, -22.70), (-4.54, -22.16), P("S2_GPIO16")],
    ],
    "CC_MOSI": [
        [P("E07_6_MOSI"), (30.27, -20.80), P("JP3_R")],
        [P("JP3_L"), (-25.0, -20.80), (-26.3, -19.50), (-26.3, -18.2), (-27.42, -17.08), P("S2_GPIO7")],
    ],
    "CC_GDO2": [
        [P("E07_8_GDO2"), (32.81, -18.30), P("JP2_R")],
        [P("JP2_L"), (-23.6, -18.30), (-24.8, -17.10), (-24.8, -15.7), (-25.96, -14.54), P("S2_GPIO5")],
    ],

    # 6x Kailh Choc V1 Buttons (ALL 100% back copper, zero jumpers, zero Wi-Fi KO, zero NPTH hits!)
    "SW6": [
        [P("SW6_1"), (-26.0, -9.5), (-28.5, -12.00), P("S2_GPIO3")],
    ],
    "SW3": [
        # Stays cleanly at Y = +2.05 (+1.22 mm ABOVE WIFI_KO top Y=+0.5, +0.68 mm below SW3_STAB1!) -> X=-8.4
        [P("SW3_2"), (-22.8, 2.85), (-22.0, 2.05), (-9.0, 2.05), (-8.4, 1.45), (-8.4, -7.8), P("S2_GPIO39")],
    ],
    "SW1": [
        # Routes cleanly over SW2_STAB2 (0, +15) at Y = +18.0 -> drops at X=-8.2 (left of SW2_1!), jogs to X=-7.15
        [P("SW1_1"), (13.1, 16.5), (11.6, 18.0), (-6.7, 18.0), (-8.2, 16.5), (-8.2, 5.2), (-7.15, 4.15), (-7.15, -9.15), (-10.0, -12.00), P("S2_GPIO37")],
    ],
    "SW2": [
        # Drops at X = -5.9 (clear of SW2_2!) then X = -5.6 -> S2_GPIO35 (-14.54)
        [P("SW2_1"), (-5.9, 2.5), (-5.6, 2.2), (-5.6, -10.1), (-10.04, -14.54), P("S2_GPIO35")],
    ],
    "SW5": [
        # Passes cleanly above SW5_STAB2 (0, -4.0) at Y = -1.5 -> drops at X=-4.2 -> S2_GPIO33 (-17.08)
        [P("SW5_2"), (3.8, -2.5), (2.8, -1.5), (-3.2, -1.5), (-4.2, -2.5), (-4.2, -11.3), (-9.98, -17.08), P("S2_GPIO33")],
    ],
    "SW4": [
        # Passes cleanly through Y = -6.55 (between SW5_PEG & SW5_STAB2, below SW5_2!) -> X=-2.8 -> S2_GPIO18 (-19.62)
        [P("SW4_1"), (13.1, -8.0), (11.65, -6.55), (-1.8, -6.55), (-2.8, -7.55), (-2.8, -12.4), (-10.02, -19.62), P("S2_GPIO18")],
    ],
}

# ============================================================================
# 3. Exact Euclidean DRC + Notched Outline + Wi-Fi RF Keep-Out + Connectivity
# ============================================================================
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

def seg_rect_dist(ax, ay, bx, by, x0, x1, y0, y1):
    if (x0 <= ax <= x1 and y0 <= ay <= y1) or (x0 <= bx <= x1 and y0 <= by <= y1):
        return 0.0
    edges = [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]
    return min(seg_seg_dist(ax, ay, bx, by, ex0, ey0, ex1, ey1) for ex0, ey0, ex1, ey1 in edges)

def pt_rect_dist(px, py, x0, x1, y0, y1):
    dx = max(x0 - px, 0.0, px - x1)
    dy = max(y0 - py, 0.0, py - y1)
    return math.hypot(dx, dy)

def verify_all():
    segs = []
    for net, polys in ROUTES.items():
        tw = TRACE_PWR if net in ("GND", "3V3", "5V") else TRACE_SIG
        for poly in polys:
            for i in range(len(poly) - 1):
                segs.append((net, tw, poly[i][0], poly[i][1], poly[i+1][0], poly[i+1][1]))

    viols = []
    mt2t = mt2p = mt2h = mp2p = mp2h = m_wifi = m_notch = 999.0
    wx0, wx1, wy0, wy1 = WIFI_KO

    for n1, w1, ax, ay, bx, by in segs:
        for (px, py) in ((ax, ay), (bx, by)):
            if abs(px) + w1/2 > 35.0 - MIN_CLEAR_EDGE or abs(py) + w1/2 > 35.0 - MIN_CLEAR_EDGE:
                viols.append(f"EDGE {n1}: ({px:.2f},{py:.2f})")
        dn = seg_rect_dist(ax, ay, bx, by, NOTCH_X, 36.0, NOTCH_Y, 36.0) - w1 / 2.0
        m_notch = min(m_notch, dn)
        if dn < MIN_CLEAR_EDGE:
            viols.append(f"NOTCH {n1}: {dn:.2f}mm ({ax:.1f},{ay:.1f})-({bx:.1f},{by:.1f})")
        dw = seg_rect_dist(ax, ay, bx, by, wx0, wx1, wy0, wy1) - w1 / 2.0
        m_wifi = min(m_wifi, dw)
        if dw < MIN_CLEAR_CU:
            viols.append(f"WIFI_KO {n1}: {dw:.2f}mm ({ax:.1f},{ay:.1f})-({bx:.1f},{by:.1f})")

    for pid, (px, py, dd, pd, pnet) in PADS.items():
        dn = pt_rect_dist(px, py, NOTCH_X, 36.0, NOTCH_Y, 36.0) - pd / 2.0
        if dn < MIN_CLEAR_EDGE:
            viols.append(f"NOTCH_PAD {pid}: {dn:.2f}mm")
        dw = pt_rect_dist(px, py, wx0, wx1, wy0, wy1) - pd / 2.0
        if dw < 0.0:
            viols.append(f"WIFI_KO_PAD {pid}: {dw:.2f}mm")
        for hn, hx, hy, hd in NPTH_HOLES:
            dh = math.hypot(px - hx, py - hy) - (pd + hd) / 2.0
            mp2h = min(mp2h, dh)
            if dh < MIN_CLEAR_CU:
                viols.append(f"P2H {pid}<->{hn}: {dh:.2f}mm")

    for hn, hx, hy, hd in NPTH_HOLES:
        dn = pt_rect_dist(hx, hy, NOTCH_X, 36.0, NOTCH_Y, 36.0) - hd / 2.0
        if dn < MIN_CLEAR_EDGE:
            viols.append(f"NOTCH_NPTH {hn}: {dn:.2f}mm")

    for jn, p1, p2, jnet in JUMPERS:
        ax, ay = P(p1); bx, by = P(p2)
        if seg_rect_dist(ax, ay, bx, by, wx0, wx1, wy0, wy1) < 1.0:
            viols.append(f"WIFI_KO_JUMPER {jn}")
        if seg_rect_dist(ax, ay, bx, by, NOTCH_X, 36.0, NOTCH_Y, 36.0) < 1.0:
            viols.append(f"NOTCH_JUMPER {jn}")

    for i in range(len(segs)):
        n1, w1, ax, ay, bx, by = segs[i]
        for j in range(i + 1, len(segs)):
            n2, w2, cx, cy, dx, dy = segs[j]
            if n1 == n2: continue
            d = seg_seg_dist(ax, ay, bx, by, cx, cy, dx, dy) - (w1 + w2) / 2.0
            mt2t = min(mt2t, d)
            if d < MIN_CLEAR_CU:
                viols.append(f"T2T {n1}<->{n2}: {d:.2f}mm")

    for n1, w1, ax, ay, bx, by in segs:
        for pid, (px, py, dd, pd, pnet) in PADS.items():
            if pnet == n1: continue
            d = dist_pt_seg(px, py, ax, ay, bx, by) - (w1 + pd) / 2.0
            mt2p = min(mt2p, d)
            if d < MIN_CLEAR_CU:
                viols.append(f"T2P {n1}<->{pid}({pnet}): {d:.2f}mm")

    for n1, w1, ax, ay, bx, by in segs:
        for hn, hx, hy, hd in NPTH_HOLES:
            d = dist_pt_seg(hx, hy, ax, ay, bx, by) - (w1 + hd) / 2.0
            mt2h = min(mt2h, d)
            if d < MIN_CLEAR_NPTH:
                viols.append(f"T2H {n1}<->{hn}: {d:.2f}mm")

    pitems = list(PADS.items())
    for i in range(len(pitems)):
        k1, (x1, y1, _, p1, n1) = pitems[i]
        for j in range(i + 1, len(pitems)):
            k2, (x2, y2, _, p2, n2) = pitems[j]
            if n1 == n2: continue
            d = math.hypot(x1 - x2, y1 - y2) - (p1 + p2) / 2.0
            mp2p = min(mp2p, d)
            if d < MIN_CLEAR_CU:
                viols.append(f"P2P {k1}({n1})<->{k2}({n2}): {d:.2f}mm")

    # Graph connectivity check
    adj = {k: set() for k in PADS}
    for _, p1, p2, _ in JUMPERS:
        adj[p1].add(p2); adj[p2].add(p1)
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

    print(f"DRC PASS CHECK: T2T={mt2t:.2f}mm | T2P={mt2p:.2f}mm | T2H={mt2h:.2f}mm | P2P={mp2p:.2f}mm | WiFi_KO={m_wifi:.2f}mm | Notch={m_notch:.2f}mm")
    print(f"Violations ({len(viols)}):", viols)
    print(f"Unconnected ({len(unconn)}):", unconn)
    assert len(viols) == 0 and len(unconn) == 0, "DRC FAILED!"
    return mt2t, mt2p, mt2h, mp2p, m_wifi, m_notch

# ============================================================================
# 4. Generate 1:1 mm CNC-Ready Routed PCB SVG (BACK COPPER VIEW — Direct CAM!)
# ============================================================================
def write_routed_svg(path, stats):
    mt2t, mt2p, mt2h, mp2p, m_wifi, m_notch = stats
    wx0, wx1, wy0, wy1 = WIFI_KO

    def net_color(net):
        if net == "3V3": return "#ef4444"
        if net == "5V": return "#f97316"
        if net == "GND": return "#22c55e"
        if net.startswith("CC_"): return "#f59e0b"
        return "#38bdf8"

    L = []
    L.append('<?xml version="1.0" encoding="UTF-8"?>')
    L.append('<svg xmlns="http://www.w3.org/2000/svg" width="92mm" height="106mm" viewBox="-46 -50 92 106">')
    L.append('  <title>Jarolift 6-Button 1-Sided CNC PCB — Internal Antenna Variant (Back Copper View · Direct CAM)</title>')
    L.append('  <defs>')
    L.append('    <pattern id="ruboutHatch" width="2.2" height="2.2" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">')
    L.append('      <line x1="0" y1="0" x2="0" y2="2.2" stroke="#f43f5e" stroke-width="0.35" stroke-opacity="0.55"/>')
    L.append('    </pattern>')
    L.append('  </defs>')
    L.append('  <rect x="-46" y="-50" width="92" height="106" fill="#0f172a"/>')

    # Case reference (SOLID top wall, offset USB-C at X_back = -21.5 mm, rear cable slot at X_back = +6.0)
    L.append('  <g id="case-ref">')
    L.append('    <rect x="-40" y="-40" width="80" height="80" rx="3" fill="none" stroke="#475569" stroke-width="0.28" stroke-dasharray="1.5,1"/>')
    L.append('    <rect x="-37.2" y="-37.2" width="74.4" height="74.4" rx="1.6" fill="none" stroke="#334155" stroke-width="0.2"/>')
    # Offset bottom USB-C slot (X_back = -21.5 -> -28.25..-14.75, Y_svg = +37.2..+40.2)
    L.append('    <rect x="-28.25" y="37.2" width="13.5" height="3.0" fill="#94a3b8" fill-opacity="0.22" stroke="#cbd5e1" stroke-width="0.22"/>')
    # Rear cable slot (Front X=-6.0 -> Back X=+6.0, Front Y=-2.0 -> Y_svg=+2.0)
    L.append('    <rect x="-1.0" y="-2.5" width="14" height="9" rx="4.5" fill="none" stroke="#64748b" stroke-width="0.22" stroke-dasharray="1,0.8"/>')
    L.append('  </g>')

    # Notched Board Outline (cuts out X_back in [+23.0, +35.0], Y in [-10.0, +35.0] -> Y_svg in [-35.0, +10.0])
    L.append('  <g id="board-outline">')
    L.append('    <polygon points="-35,-35 23,-35 23,10 35,10 35,35 -35,35" fill="#1b2a1e" stroke="#4ade80" stroke-width="0.38"/>')
    L.append('    <rect x="23" y="-35" width="12" height="45" fill="#eab308" fill-opacity="0.06" stroke="#eab308" stroke-width="0.22" stroke-dasharray="1.2,0.8"/>')
    L.append('    <text x="29.0" y="-29.5" text-anchor="middle" font-family="monospace" font-size="1.5" fill="#fde047">433 MHz</text>')
    L.append('    <text x="29.0" y="-27.3" text-anchor="middle" font-family="monospace" font-size="1.4" fill="#fde047">PCB NOTCH</text>')
    L.append('    <text x="29.0" y="-25.2" text-anchor="middle" font-family="monospace" font-size="1.25" fill="#fcd34d">(No FR4/Cu)</text>')
    L.append('  </g>')

    # Explicit 2.4 GHz Wi-Fi Antenna Copper-Free Rubout Zone (CNC Pocket / Rubout Layer!)
    # Note: SVG Y = -Y_back, so Y_back in [-7.5, +0.5] -> Y_svg in [-0.5, +7.5]
    L.append('  <g id="wifi-copper-keepout-rubout">')
    L.append(f'    <rect x="{wx0:.2f}" y="{-wy1:.2f}" width="{wx1-wx0:.2f}" height="{wy1-wy0:.2f}" fill="url(#ruboutHatch)" stroke="#f43f5e" stroke-width="0.32" stroke-dasharray="1.2,0.6"/>')
    L.append(f'    <text x="{(wx0+wx1)/2:.2f}" y="{-(wy0+wy1)/2 - 0.8:.2f}" text-anchor="middle" font-family="monospace" font-size="1.55" font-weight="bold" fill="#fda4af">2.4 GHz Wi-Fi RUBOUT</text>')
    L.append(f'    <text x="{(wx0+wx1)/2:.2f}" y="{-(wy0+wy1)/2 + 1.4:.2f}" text-anchor="middle" font-family="monospace" font-size="1.25" fill="#fecdd3">22×8 mm · REMOVE ALL COPPER</text>')
    L.append('  </g>')

    # Component reference outlines (BACK VIEW)
    L.append('  <g id="component-ref">')
    for sw, (cx, cy) in SW_BACK.items():
        L.append(f'    <rect x="{cx-7.5:.2f}" y="{-cy-7.5:.2f}" width="15" height="15" fill="none" stroke="#38bdf8" stroke-width="0.2" stroke-opacity="0.42"/>')
        L.append(f'    <text x="{cx-6.6:.2f}" y="{-cy-5.2:.2f}" font-family="monospace" font-size="1.75" fill="#7dd3fc" opacity="0.8">{sw}</text>')
    # E07-M1101D-SMA @ X_back = +29.0, Y = -29.0..-1.0 (Y_svg = +1.0..+29.0) + internal stubby antenna (Y = -1.0..+37.0 -> Y_svg = -37.0..+1.0)
    L.append('    <rect x="21.5" y="1.0" width="15.0" height="28.0" fill="#f59e0b" fill-opacity="0.08" stroke="#f59e0b" stroke-width="0.25" stroke-dasharray="1.2,0.6"/>')
    # Internal stubby 433 MHz SMA antenna (Ø 9.5 mm base + Ø 8.0 mm body inside the PCB notch!)
    L.append('    <rect x="25.82" y="-8.6" width="6.36" height="9.6" fill="#eab308" fill-opacity="0.40" stroke="#fde047" stroke-width="0.22"/>')
    L.append('    <rect x="24.25" y="-36.5" width="9.5" height="35.4" rx="3.2" fill="#facc15" fill-opacity="0.14" stroke="#fde047" stroke-width="0.24" stroke-dasharray="1.0,0.6"/>')
    L.append('    <text x="29.0" y="14.2" text-anchor="middle" font-family="monospace" font-size="1.65" fill="#fcd34d">E07-M1101D</text>')
    L.append('    <text x="29.0" y="16.4" text-anchor="middle" font-family="monospace" font-size="1.35" fill="#fcd34d">(Chip Side Up)</text>')
    # ESP32-S2 Mini @ X_back = -21.5, Y = -35.5..-1.2 (Y_svg = +1.2..+35.5)
    L.append('    <rect x="-34.2" y="1.2" width="25.4" height="34.3" fill="#f59e0b" fill-opacity="0.05" stroke="#f59e0b" stroke-width="0.25" stroke-dasharray="1.2,0.6"/>')
    L.append('    <rect x="-26.0" y="29.0" width="9.0" height="7.5" rx="0.8" fill="#cbd5e1" fill-opacity="0.30" stroke="#e2e8f0" stroke-width="0.22"/>')
    # C1 100nF ceramic cap outline
    L.append('    <rect x="20.7" y="23.6" width="3.0" height="5.1" rx="0.7" fill="none" stroke="#a78bfa" stroke-width="0.22" stroke-dasharray="0.6,0.4"/>')
    L.append('    <text x="20.0" y="23.2" text-anchor="end" font-family="monospace" font-size="1.35" fill="#c4b5fd">C1 100nF</text>')
    L.append('  </g>')

    # DRC-Verified Back-Copper GND Pour (0.75 mm isolation, thermal moats, 0 floating islands, 0 Cu in Wi-Fi KO!)
    import gnd_pour as gp
    board_pts = [(-35, -35), (35, -35), (35, NOTCH_Y), (NOTCH_X, NOTCH_Y), (NOTCH_X, 35), (-35, 35)]
    pour_polys, pour_m = gp.build_gnd_pour(board_pts, ROUTES, PADS, NPTH_HOLES, wifi_ko=WIFI_KO)
    pour_paths = gp.polygons_to_svg_paths(pour_polys)
    print(f"GND Pour (internal): {pour_m['area_mm2']:.1f} mm² ({pour_m['area_pct']:.1f}%), {pour_m['islands_kept']} GND zones, 0 floating, min Cu gap={pour_m['min_cu_gap']:.2f}mm")

    L.append('  <g id="copper-gnd-pour-back" fill="#22c55e" fill-opacity="0.26" fill-rule="evenodd" stroke="#22c55e" stroke-width="0.18" stroke-opacity="0.72">')
    for d_str in pour_paths:
        L.append(f'    <path d="{d_str}"/>')
    L.append('  </g>')

    # Copper traces on BACK layer
    L.append('  <g id="copper-traces-back" fill="none" stroke-linecap="round" stroke-linejoin="round">')
    for net, polys in ROUTES.items():
        tw = TRACE_PWR if net in ("GND", "3V3", "5V") else TRACE_SIG
        col = net_color(net)
        for poly in polys:
            pts = " ".join(f"{x:.3f},{-y:.3f}" for x, y in poly)
            L.append(f'    <polyline data-net="{net}" points="{pts}" stroke="{col}" stroke-width="{tw:.2f}"/>')
    L.append('  </g>')

    # Front-side straight wire bridges (non-copper front side!)
    L.append('  <g id="front-wire-bridges">')
    for jn, p1, p2, jnet in JUMPERS:
        x1, y1 = P(p1); x2, y2 = P(p2)
        L.append(f'    <line x1="{x1:.2f}" y1="{-y1:.2f}" x2="{x2:.2f}" y2="{-y2:.2f}" stroke="#e2e8f0" stroke-width="0.52" stroke-dasharray="1.2,0.8"/>')
        mx, my = (x1 + x2) / 2.0, -(y1 + y2) / 2.0
        if abs(x1 - x2) < 1.0:
            L.append(f'    <text x="{mx+1.3:.2f}" y="{my+0.4:.2f}" font-family="monospace" font-size="1.3" fill="#e2e8f0">{jn}</text>')
        else:
            L.append(f'    <text x="{mx:.2f}" y="{my-0.9:.2f}" text-anchor="middle" font-family="monospace" font-size="1.3" fill="#e2e8f0">{jn}</text>')
    L.append('  </g>')

    # Copper pads on BACK layer
    L.append('  <g id="copper-pads-back">')
    for pid, (x, y, dd, pd, net) in PADS.items():
        col = "#94a3b8" if net.startswith("NC") else net_color(net)
        if pid == "E07_1_GND":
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

    # Annotations & CNC summary
    L.append('  <g id="annotations" font-family="monospace">')
    L.append('    <text x="0" y="-46.0" text-anchor="middle" font-size="2.1" font-weight="bold" fill="#f8fafc">Internal-Antenna 1-Sided CNC PCB (BACK COPPER VIEW — Ready to Mill)</text>')
    L.append('    <text x="0" y="-42.6" text-anchor="middle" font-size="1.5" fill="#94a3b8">Solid Top Wall · 12×45 mm 433 MHz Notch · 22×8 mm 2.4 GHz Wi-Fi Copper Rubout</text>')
    L.append('    <text x="-21.5" y="39.4" text-anchor="middle" font-size="1.55" fill="#e2e8f0">USB-C (Offset)</text>')
    L.append('    <text x="-5.5" y="25.0" text-anchor="middle" font-size="1.35" fill="#fb923c">+5V</text>')
    L.append('    <text x="-1.5" y="23.0" text-anchor="middle" font-size="1.35" fill="#4ade80">GND</text>')
    L.append('    <text x="25.19" y="29.4" text-anchor="middle" font-size="1.2" fill="#4ade80">1:GND</text>')
    L.append(f'    <text x="-43" y="45.0" font-size="1.65" fill="#94a3b8">DRC PASS (0 viols): Cu-Cu≥{min(mt2t,mt2p):.2f}mm · Cu-NPTH≥{mt2h:.2f}mm · WiFi KO≥{m_wifi:.2f}mm · Notch≥{m_notch:.2f}mm</text>')
    L.append(f'    <text x="-43" y="48.2" font-size="1.65" fill="#94a3b8">CNC Tools: 60° V+1/16" (0.15mm Cu) · 1/32" ({len(PADS)} drills) · 1/16" (6×Ø3.4 + 12×Ø1.9mm Choc + notched outline)</text>')
    L.append('    <text x="-43" y="51.4" font-size="1.60" fill="#cbd5e1">B.Cu Colors: ■3V3 ■5V ■GND ■CC1101 SPI/GDO ■SW1-6  |  - - JP1–JP4 Front Wire Bridges (Outside RF/Switches)</text>')
    L.append('  </g>')
    L.append('</svg>')

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"Wrote routed PCB SVG: {path}")

# ============================================================================
# 5. Generate Clean Electrical Schematic SVG (Internal-Antenna Variant)
# ============================================================================
def write_schematic_svg(path):
    L = []
    L.append('<?xml version="1.0" encoding="UTF-8"?>')
    L.append('<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="690" viewBox="0 0 1040 690">')
    L.append('  <title>Jarolift 6-Button Shutter Controller — Internal-Antenna Variant Schematic</title>')
    L.append('  <rect width="1040" height="690" fill="#0f172a"/>')
    L.append('  <style>')
    L.append('    .title { font: bold 18px ui-monospace, monospace; fill: #f8fafc; }')
    L.append('    .sub   { font: 12px ui-monospace, monospace; fill: #94a3b8; }')
    L.append('    .blk   { fill: #1e293b; stroke: #475569; stroke-width: 2; rx: 6; }')
    L.append('    .hdr   { font: bold 13px ui-monospace, monospace; fill: #f8fafc; }')
    L.append('    .pin   { font: 11px ui-monospace, monospace; fill: #cbd5e1; }')
    L.append('    .net   { font: bold 11px ui-monospace, monospace; }')
    L.append('    .w_btn { stroke: #38bdf8; stroke-width: 2; fill: none; }')
    L.append('    .w_gnd { stroke: #22c55e; stroke-width: 2.5; fill: none; }')
    L.append('  </style>')

    L.append('  <text x="30" y="34" class="title">Jarolift 433 MHz Smart Shutter Controller — Internal-Antenna Variant Schematic</text>')
    L.append('  <text x="30" y="54" class="sub">ESP32-S2 Mini on Right (2.4 GHz Copper Rubout) · E07-M1101D-SMA on Left (Internal Stubby in PCB Notch) · 6× Kailh Choc V1</text>')

    # --- U1: Wemos ESP32-S2 Mini (Center) ---
    L.append('  <rect x="360" y="95" width="260" height="390" class="blk"/>')
    L.append('  <text x="490" y="122" text-anchor="middle" class="hdr">U1: Wemos ESP32-S2 Mini</text>')
    L.append('  <text x="490" y="139" text-anchor="middle" class="sub">Outer 2×1×8 Rows (J2 &amp; J3)</text>')

    u1_left = [
        ("EN",     "NC",      "#64748b"),
        ("GPIO3",  "SW6",     "#38bdf8"),
        ("GPIO5",  "CC_GDO2", "#f59e0b"),
        ("GPIO7",  "CC_MOSI", "#f59e0b"),
        ("GPIO9",  "CC_GDO0", "#f59e0b"),
        ("GPIO11", "CC_SCK",  "#f59e0b"),
        ("GPIO12", "CC_MISO", "#f59e0b"),
        ("3V3",    "3V3",     "#ef4444"),
    ]
    u1_right = [
        ("GPIO39", "SW3",     "#38bdf8"),
        ("GPIO37", "SW1",     "#38bdf8"),
        ("GPIO35", "SW2",     "#38bdf8"),
        ("GPIO33", "SW5",     "#38bdf8"),
        ("GPIO18", "SW4",     "#38bdf8"),
        ("GPIO16", "CC_CSN",  "#f59e0b"),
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
    L.append('  <line x1="137" y1="95" x2="137" y2="70" stroke="#fde047" stroke-width="2"/>')
    L.append('  <polyline points="127,70 137,82 147,70" fill="none" stroke="#fde047" stroke-width="2"/>')
    L.append('  <text x="155" y="80" class="net" fill="#fde047">Internal Stubby (≤36 mm)</text>')

    # C1 100nF Decoupling Cap below U2
    L.append('  <rect x="35" y="425" width="205" height="60" class="blk"/>')
    L.append('  <text x="137" y="447" text-anchor="middle" class="hdr">C1: 100 nF Ceramic</text>')
    L.append('  <text x="137" y="468" text-anchor="middle" class="sub">Across 3V3 &amp; GND near U2 (2.54mm)</text>')

    # --- SW1..SW6 Bank (Right) ---
    L.append('  <rect x="755" y="95" width="255" height="390" class="blk"/>')
    L.append('  <text x="882" y="122" text-anchor="middle" class="hdr">SW1–SW6: Kailh Choc V1</text>')
    L.append('  <text x="882" y="139" text-anchor="middle" class="sub">Active-Low (Internal 45k Pull-Up)</text>')
    sw_list = [
        ("SW1 (Top-Left)",  "GPIO37"),
        ("SW2 (Top-Mid)",   "GPIO35"),
        ("SW3 (Top-Right)", "GPIO39"),
        ("SW4 (Bot-Left)",  "GPIO18"),
        ("SW5 (Bot-Mid)",   "GPIO33"),
        ("SW6 (Bot-Right)", "GPIO3"),
    ]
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

    # --- Notes Box (Bottom) ---
    L.append('  <rect x="35" y="510" width="975" height="155" class="blk"/>')
    L.append('  <text x="55" y="536" class="hdr">Internal-Antenna Variant — Firmware, RF &amp; Build Notes</text>')
    L.append('  <text x="55" y="560" class="pin">• Power: Offset USB-C on U1 (X=+21.5 mm) OR solder 5V + GND wires through the rear wall slot to PWR_5V &amp; PWR_GND pads.</text>')
    L.append('  <text x="55" y="582" class="pin">• CC1101 SPI (ESPHome / Arduino): SCK=GPIO11, MISO=GPIO12, MOSI=GPIO7, CSN=GPIO16, GDO0=GPIO9, GDO2=GPIO5 (strictly 3.3V!).</text>')
    L.append('  <text x="55" y="604" class="pin">• Buttons (INPUT_PULLUP, active LOW): SW1=GPIO37, SW2=GPIO35, SW3=GPIO39, SW4=GPIO18, SW5=GPIO33, SW6=GPIO3.</text>')
    L.append('  <text x="55" y="626" class="pin">• RF Hygiene: 12×45 mm PCB cutout notch behind internal 433 MHz stubby (≤36 mm) + 22×8 mm milled copper-free window behind ESP Wi-Fi.</text>')
    L.append('  <text x="55" y="648" class="pin">• Front Bridges (non-copper side, bare FR4 below switches): JP1 (3V3), JP2 (CC_GDO2), JP3 (CC_MOSI), JP4 (GND).</text>')
    L.append('</svg>')

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"Wrote schematic SVG: {path}")

if __name__ == "__main__":
    stats = verify_all()
    write_routed_svg("pcb/internal-antenna/kailh_choc_pcb_internal.svg", stats)
    write_schematic_svg("pcb/internal-antenna/kailh_choc_schematic_internal.svg")
