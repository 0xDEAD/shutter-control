#!/usr/bin/env python3
"""
Exact GEOS/Shapely Hobby-CNC Ground Copper Pour Generator & DRC Verifier.
Features:
  - 0.75 mm isolation gap around all non-GND traces & pads (no solder bridges!)
  - 0.70 mm clearance around NPTH holes, >= 0.80 mm edge/notch pullback
  - 100% bare FR4 inside Wi-Fi RF keep-out rubout zone (+0.50 mm extra margin)
  - Thermal-relief clearance moats around GND pads (existing 0.85 mm GND traces
    serve as clean thermal necks so hand-soldering is effortless!)
  - Morphological opening (min copper width >= 0.90 mm) removes fragile CNC slivers
  - Connected-component filter keeps ONLY polygons electrically tied to GND
    (ZERO floating / orphaned islands!)
"""
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union


def build_gnd_pour(
    board_poly_pts,
    routes,
    pads,
    npth_holes,
    trace_sig=0.65,
    trace_pwr=0.85,
    iso_gap=0.75,
    npth_gap=0.70,
    edge_pullback=0.80,
    thermal_gap=0.65,
    min_neck=0.90,
    min_area=6.0,
    wifi_ko=None,
):
    """Returns (pour_polygons_list, metrics_dict)."""
    # 1. Inset board outline
    board = Polygon(board_poly_pts)
    usable = board.buffer(-edge_pullback, join_style=2)

    # 2. Build non-GND clearance mask + GND trace geometry
    non_gnd_shapes = []
    non_gnd_raw = []
    gnd_trace_shapes = []

    for net, polys in routes.items():
        tw = trace_pwr if net in ("GND", "3V3", "5V") else trace_sig
        for poly in polys:
            ls = LineString(poly)
            if net == "GND":
                gnd_trace_shapes.append(ls.buffer(tw / 2.0, cap_style=1, join_style=1))
            else:
                non_gnd_raw.append((net, ls.buffer(tw / 2.0, cap_style=1, join_style=1)))
                non_gnd_shapes.append(ls.buffer(tw / 2.0 + iso_gap, cap_style=1, join_style=1))

    gnd_pad_moats = []
    for pid, (px, py, dd, pd, pnet) in pads.items():
        pt = Point(px, py)
        if pnet == "GND":
            # Thermal-relief moat around GND pads (existing 0.85 mm GND traces bridge cleanly across!)
            gnd_pad_moats.append(pt.buffer(pd / 2.0 + thermal_gap))
        else:
            non_gnd_raw.append((f"PAD:{pid}", pt.buffer(pd / 2.0)))
            non_gnd_shapes.append(pt.buffer(pd / 2.0 + iso_gap))

    npth_raw = []
    for hn, hx, hy, hd in npth_holes:
        pt = Point(hx, hy)
        npth_raw.append((hn, pt.buffer(hd / 2.0)))
        non_gnd_shapes.append(pt.buffer(hd / 2.0 + npth_gap))

    wifi_box = None
    if wifi_ko is not None:
        wx0, wx1, wy0, wy1 = wifi_ko
        wifi_box = box(wx0, wy0, wx1, wy1)
        non_gnd_shapes.append(wifi_box.buffer(0.50, join_style=2))

    keepout_union = unary_union(non_gnd_shapes + gnd_pad_moats)
    raw_pour = usable.difference(keepout_union)

    # 3. Remove thin CNC slivers (< min_neck) via morphological opening, then re-clip
    #    against exact keepout_union so clearances are mathematically guaranteed!
    opened = raw_pour.buffer(-min_neck / 2.0, join_style=1).buffer(min_neck / 2.0, join_style=1)
    cleaned = opened.intersection(raw_pour)

    # 4. Keep ONLY polygons electrically connected to the GND trace network (zero floating islands!)
    gnd_net_geom = unary_union(gnd_trace_shapes) if gnd_trace_shapes else Polygon()
    candidates = []
    if cleaned.geom_type == "Polygon":
        candidates = [cleaned]
    elif cleaned.geom_type == "MultiPolygon":
        candidates = list(cleaned.geoms)
    elif cleaned.geom_type == "GeometryCollection":
        candidates = [g for g in cleaned.geoms if g.geom_type == "Polygon"]

    kept = []
    dropped_islands = 0
    for poly in candidates:
        if poly.area < min_area:
            dropped_islands += 1
            continue
        # Must overlap GND trace network by at least 0.1 mm^2 (solid galvanic tie!)
        if poly.intersection(gnd_net_geom).area >= 0.10:
            kept.append(poly)
        else:
            dropped_islands += 1

    # 5. Exact Euclidean DRC verification on kept pour polygons
    pour_union = unary_union(kept) if kept else Polygon()
    min_cu_gap = 999.0
    for lbl, geom in non_gnd_raw:
        if not pour_union.is_empty:
            d = pour_union.distance(geom)
            if d < min_cu_gap:
                min_cu_gap = d
    min_npth_gap = 999.0
    for hn, geom in npth_raw:
        if not pour_union.is_empty:
            d = pour_union.distance(geom)
            if d < min_npth_gap:
                min_npth_gap = d
    min_wifi_gap = 999.0
    if wifi_box is not None and not pour_union.is_empty:
        min_wifi_gap = pour_union.distance(wifi_box)

    total_area = sum(p.area for p in kept)
    metrics = {
        "islands_kept": len(kept),
        "islands_dropped": dropped_islands,
        "area_mm2": total_area,
        "area_pct": 100.0 * total_area / board.area,
        "min_cu_gap": min_cu_gap,
        "min_npth_gap": min_npth_gap,
        "min_wifi_gap": min_wifi_gap,
    }
    assert min_cu_gap >= iso_gap - 0.02, f"Pour Cu gap violation: {min_cu_gap:.3f}mm"
    assert min_npth_gap >= npth_gap - 0.02, f"Pour NPTH gap violation: {min_npth_gap:.3f}mm"
    if wifi_box is not None:
        assert min_wifi_gap >= 0.48, f"Pour WiFi KO violation: {min_wifi_gap:.3f}mm"
    return kept, metrics


def polygons_to_svg_paths(polygons, simplify_tol=0.04):
    """Convert Shapely polygons (in Back-View mm, +Y up) to SVG path 'd' strings (Y flipped)."""
    paths = []
    for poly in polygons:
        sp = poly.simplify(simplify_tol, preserve_topology=True)
        if sp.is_empty:
            continue
        sub_polys = [sp] if sp.geom_type == "Polygon" else list(sp.geoms)
        for p in sub_polys:
            parts = []
            ext = list(p.exterior.coords)
            if len(ext) >= 3:
                parts.append(
                    "M " + " L ".join(f"{x:.2f},{-y:.2f}" for x, y in ext[:-1]) + " Z"
                )
            for hole in p.interiors:
                hc = list(hole.coords)
                if len(hc) >= 3:
                    parts.append(
                        "M " + " L ".join(f"{x:.2f},{-y:.2f}" for x, y in hc[:-1]) + " Z"
                    )
            if parts:
                paths.append(" ".join(parts))
    return paths


def polygons_to_json_rings(polygons, simplify_tol=0.10):
    """Compact [[x,y],...] rings for HTML canvas rendering."""
    out = []
    for poly in polygons:
        sp = poly.simplify(simplify_tol, preserve_topology=True)
        if sp.is_empty:
            continue
        sub_polys = [sp] if sp.geom_type == "Polygon" else list(sp.geoms)
        for p in sub_polys:
            ext = [[round(x, 2), round(y, 2)] for x, y in list(p.exterior.coords)[:-1]]
            holes = [
                [[round(x, 2), round(y, 2)] for x, y in list(h.coords)[:-1]]
                for h in p.interiors
            ]
            out.append({"ext": ext, "holes": holes})
    return out
