#!/usr/bin/env python3
"""Verify binary or ASCII STL files for watertightness, manifoldness, bbox, and volume."""
import math
import struct
import sys
from collections import defaultdict

def read_stl(path):
    with open(path, "rb") as f:
        data = f.read()
    # Check binary STL length
    if len(data) >= 84:
        n_tris = struct.unpack("<I", data[80:84])[0]
        if 84 + n_tris * 50 == len(data):
            tris = []
            off = 84
            for _ in range(n_tris):
                vals = struct.unpack("<12fH", data[off:off+50])
                off += 50
                a = (round(vals[3], 4), round(vals[4], 4), round(vals[5], 4))
                b = (round(vals[6], 4), round(vals[7], 4), round(vals[8], 4))
                c = (round(vals[9], 4), round(vals[10], 4), round(vals[11], 4))
                tris.append((a, b, c))
            return tris, "binary"
    # Fallback ASCII STL
    tris = []
    verts = []
    for line in data.decode("utf-8", errors="ignore").splitlines():
        s = line.strip()
        if s.startswith("vertex "):
            parts = s.split()
            verts.append((round(float(parts[1]), 4), round(float(parts[2]), 4), round(float(parts[3]), 4)))
            if len(verts) == 3:
                tris.append(tuple(verts))
                verts = []
    return tris, "ascii"

def verify(path):
    tris, fmt = read_stl(path)
    edges = defaultdict(int)
    vol = 0.0
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    for a, b, c in tris:
        for p in (a, b, c):
            for k in range(3):
                mn[k] = min(mn[k], p[k])
                mx[k] = max(mx[k], p[k])
        cr = (b[1]*c[2] - b[2]*c[1], b[2]*c[0] - b[0]*c[2], b[0]*c[1] - b[1]*c[0])
        vol += (a[0]*cr[0] + a[1]*cr[1] + a[2]*cr[2]) / 6.0
        for u, v in ((a, b), (b, c), (c, a)):
            edges[(u, v)] += 1
    bad = [e for e, cnt in edges.items() if cnt != 1 or edges.get((e[1], e[0]), 0) != 1]
    print(f"=== {path} ({fmt}) ===")
    print(f"  Triangles : {len(tris)}")
    print(f"  Manifold  : {'PASS' if not bad else f'FAIL ({len(bad)} bad edges)'}")
    print(f"  BBox (mm) : X=[{mn[0]:.2f}, {mx[0]:.2f}] ({mx[0]-mn[0]:.2f})  Y=[{mn[1]:.2f}, {mx[1]:.2f}] ({mx[1]-mn[1]:.2f})  Z=[{mn[2]:.2f}, {mx[2]:.2f}] ({mx[2]-mn[2]:.2f})")
    print(f"  Volume    : {vol:.1f} mm^3 ({vol*0.00124:.1f} g PLA @ 100%)")
    return len(bad) == 0 and vol > 0

if __name__ == "__main__":
    ok = all(verify(p) for p in sys.argv[1:])
    sys.exit(0 if ok else 1)
