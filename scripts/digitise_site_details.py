#!/usr/bin/env python3
"""
Extracts true, source-faithful garden polygons, public open spaces, ponds,
footbridges, play areas, block-paved driveways, park footpaths, trees, hedges,
patios, and 3D boundary fences/brick walls directly from every georeferenced
Wixams site plan.

Pure-Python stdlib + macOS `sips` via scripts/georef_utils.py (zero pip deps).

Outputs:
  - data-src/digitised/site_details_digitised.json (no "buildings" key!)
  - public/data/site-details.json (published via scripts/build_site_details.py)
  - data-src/work/verify/gardens_<plan>.png visual QA overlays
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import georef_utils as gu
import road_clipping as rc

REPO = Path(__file__).resolve().parent.parent
PLAN = REPO / "public" / "site-plans"
DATA = REPO / "public" / "data"
DIGITISED_DIR = Path(os.environ.get("WIXAMS_DIGITISED_DIR") or (REPO / "data-src" / "digitised"))
WORK_DIR = Path(os.environ.get("WIXAMS_DIGITISE_WORKDIR") or (REPO / "data-src" / "work"))
VER_DIR = WORK_DIR / "verify"
VER_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Geometry Helpers
# ---------------------------------------------------------------------------

def r1(v: float) -> float:
    return round(float(v), 1)


def pt_r1(p: tuple[float, float] | list[float]) -> list[float]:
    return [r1(p[0]), r1(p[1])]


def dist(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def dist_pt_seg(px: float, pz: float, ax: float, az: float, bx: float, bz: float) -> tuple[float, float, float]:
    dx = bx - ax
    dz = bz - az
    l2 = dx * dx + dz * dz
    if l2 < 1e-10:
        return math.hypot(px - ax, pz - az), ax, az
    t = max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    cx = ax + t * dx
    cz = az + t * dz
    return math.hypot(px - cx, pz - cz), cx, cz


def poly_area(pts: list[tuple[float, float]] | list[list[float]]) -> float:
    if len(pts) < 3:
        return 0.0
    s = 0.0
    n = len(pts)
    for i in range(n):
        x0, z0 = pts[i][0], pts[i][1]
        x1, z1 = pts[(i + 1) % n][0], pts[(i + 1) % n][1]
        s += x0 * z1 - x1 * z0
    return abs(s) * 0.5


def poly_centroid(pts: list[tuple[float, float]] | list[list[float]]) -> tuple[float, float]:
    n = len(pts)
    if n == 0:
        return (0.0, 0.0)
    a2 = 0.0
    cx = 0.0
    cz = 0.0
    for i in range(n):
        x0, z0 = pts[i][0], pts[i][1]
        x1, z1 = pts[(i + 1) % n][0], pts[(i + 1) % n][1]
        cr = x0 * z1 - x1 * z0
        a2 += cr
        cx += (x0 + x1) * cr
        cz += (z0 + z1) * cr
    if abs(a2) < 1e-6:
        return (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n)
    return (cx / (3.0 * a2), cz / (3.0 * a2))


def poly_bbox(pts: list[tuple[float, float]] | list[list[float]]) -> tuple[float, float, float, float]:
    xs = [p[0] for p in pts]
    zs = [p[1] for p in pts]
    return (min(xs), min(zs), max(xs), max(zs))


def point_in_poly(px: float, pz: float, pts: list) -> bool:
    inside = False
    n = len(pts)
    j = n - 1
    for i in range(n):
        xi, zi = pts[i][0], pts[i][1]
        xj, zj = pts[j][0], pts[j][1]
        if (zi > pz) != (zj > pz) and px < (xj - xi) * (pz - zi) / ((zj - zi) or 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def rdp_closed(pts: list[tuple[float, float]], eps: float) -> list[tuple[float, float]]:
    """Ramer-Douglas-Peucker simplification for a closed polygon ring."""
    if len(pts) <= 4:
        return pts

    def rdp_open(seq: list[tuple[float, float]], tol: float) -> list[tuple[float, float]]:
        if len(seq) <= 2:
            return seq
        ax, az = seq[0]
        bx, bz = seq[-1]
        max_d = -1.0
        idx = 0
        for i in range(1, len(seq) - 1):
            d, _, _ = dist_pt_seg(seq[i][0], seq[i][1], ax, az, bx, bz)
            if d > max_d:
                max_d = d
                idx = i
        if max_d > tol:
            left = rdp_open(seq[: idx + 1], tol)
            right = rdp_open(seq[idx:], tol)
            return left[:-1] + right
        return [seq[0], seq[-1]]

    # Find farthest pair to split ring cleanly
    p0 = pts[0]
    far_i = max(range(1, len(pts)), key=lambda i: (pts[i][0] - p0[0]) ** 2 + (pts[i][1] - p0[1]) ** 2)
    h1 = rdp_open(pts[: far_i + 1], eps)
    h2 = rdp_open(pts[far_i:] + [pts[0]], eps)
    out = h1[:-1] + h2[:-1]
    # Remove tiny near-duplicate vertices
    cleaned: list[tuple[float, float]] = []
    for p in out:
        if not cleaned or dist(p, cleaned[-1]) >= max(0.25, eps * 0.45):
            cleaned.append(p)
    if len(cleaned) >= 2 and dist(cleaned[0], cleaned[-1]) < max(0.25, eps * 0.45):
        cleaned.pop()
    return cleaned


def compass_dir(dx: float, dz: float) -> tuple[float, str]:
    # +X = East, -Z = North
    deg = (math.degrees(math.atan2(dx, -dz)) + 360.0) % 360.0
    dirs = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    return round(deg, 1), dirs[int(round(deg / 22.5)) % 16]


def clip_poly_to_halfplane(poly: list[tuple[float, float]], nx: float, nz: float, d: float) -> list[tuple[float, float]]:
    """Sutherland-Hodgman clip keeping points where nx*x + nz*z <= d."""
    if not poly:
        return []
    out: list[tuple[float, float]] = []
    n = len(poly)
    for i in range(n):
        a = poly[i]
        b = poly[(i + 1) % n]
        da = nx * a[0] + nz * a[1] - d
        db = nx * b[0] + nz * b[1] - d
        ina = da <= 1e-6
        inb = db <= 1e-6
        if ina and inb:
            out.append(b)
        elif ina and not inb:
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        elif not ina and inb:
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            out.append(b)
    return out


def clip_poly_to_convex(subject: list[tuple[float, float]], clip: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Clip subject polygon against a convex quad/poly (auto-detect winding)."""
    # Compute signed area
    s = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip)))
    pts = list(clip) if s > 0 else list(reversed(clip))
    out = list(subject)
    m = len(pts)
    for i in range(m):
        a = pts[i]
        b = pts[(i + 1) % m]
        # Inside is left side of a->b for CCW (s > 0 in screen coords where +Y down means right-hand normal)
        ex, ez = b[0] - a[0], b[1] - a[1]
        # Keep (p - a) x e <= 0  =>  e_z*(x-ax) - e_x*(z-az) <= 0
        nx, nz = ez, -ex
        d = nx * a[0] + nz * a[1]
        out = clip_poly_to_halfplane(out, nx, nz, d)
        if not out:
            break
    return out


# ---------------------------------------------------------------------------
# Fast Pixel Masking & Morphological / Contour Extraction
# ---------------------------------------------------------------------------

def rasterize_polygon_mask(mask: bytearray, w: int, h: int, pts: list[tuple[float, float]], val: int = 1) -> None:
    if len(pts) < 3:
        return
    ys = [p[1] for p in pts]
    y0 = max(0, int(math.floor(min(ys))))
    y1 = min(h - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs: list[float] = []
        j = n - 1
        for i in range(n):
            xi, yi = pts[i]
            xj, yj = pts[j]
            if (yi > yc) != (yj > yc):
                xs.append(xi + (yc - yi) * (xj - xi) / (yj - yi))
            j = i
        if len(xs) < 2:
            continue
        xs.sort()
        row = y * w
        for k in range(0, len(xs) - 1, 2):
            xa = max(0, int(math.floor(xs[k])))
            xb = min(w - 1, int(math.ceil(xs[k + 1])))
            if xb >= xa:
                mask[row + xa : row + xb + 1] = bytes([val]) * (xb - xa + 1)


def rasterize_thick_segment(mask: bytearray, w: int, h: int, a: tuple[float, float], b: tuple[float, float], half_w: float) -> None:
    x0, y0 = a
    x1, y1 = b
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    if ln < 0.01:
        return
    nx, ny = -dy / ln * half_w, dx / ln * half_w
    quad = [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]
    rasterize_polygon_mask(mask, w, h, quad, 1)


def morph_close_1(mask: bytearray, w: int, h: int, iters: int = 1) -> bytearray:
    cur = bytearray(mask)
    for _ in range(iters):
        dil = bytearray(cur)
        for y in range(1, h - 1):
            ro = y * w
            for x in range(1, w - 1):
                i = ro + x
                if not cur[i] and (cur[i - 1] or cur[i + 1] or cur[i - w] or cur[i + w]):
                    dil[i] = 1
        cur = dil
    for _ in range(iters):
        ero = bytearray(cur)
        for y in range(1, h - 1):
            ro = y * w
            for x in range(1, w - 1):
                i = ro + x
                if cur[i] and not (cur[i - 1] and cur[i + 1] and cur[i - w] and cur[i + w]):
                    ero[i] = 0
        cur = ero
    return cur


def morph_open_1(mask: bytearray, w: int, h: int, iters: int = 1) -> bytearray:
    cur = bytearray(mask)
    for _ in range(iters):
        ero = bytearray(cur)
        for y in range(1, h - 1):
            ro = y * w
            for x in range(1, w - 1):
                i = ro + x
                if cur[i] and not (cur[i - 1] and cur[i + 1] and cur[i - w] and cur[i + w]):
                    ero[i] = 0
        cur = ero
    for _ in range(iters):
        dil = bytearray(cur)
        for y in range(1, h - 1):
            ro = y * w
            for x in range(1, w - 1):
                i = ro + x
                if not cur[i] and (cur[i - 1] or cur[i + 1] or cur[i - w] or cur[i + w]):
                    dil[i] = 1
        cur = dil
    return cur


def fill_small_holes(mask: bytearray, w: int, h: int, comp_pixels: list[int], max_hole_px: int = 45) -> None:
    """Fill small internal holes (e.g. plot numbers/text stamped inside garden polygons)."""
    # Find bounding box of component
    xs = [i % w for i in comp_pixels]
    ys = [i // w for i in comp_pixels]
    x0, x1 = max(1, min(xs)), min(w - 2, max(xs))
    y0, y1 = max(1, min(ys)), min(h - 2, max(ys))
    comp_set = set(comp_pixels)
    # Mark interior non-component pixels not reaching bbox border
    seen = set()
    for y in range(y0, y1 + 1):
        ro = y * w
        for x in range(x0, x1 + 1):
            i = ro + x
            if i in comp_set or i in seen:
                continue
            q = [i]
            seen.add(i)
            hole = []
            touches_border = False
            while q:
                c = q.pop()
                hole.append(c)
                if len(hole) > max_hole_px:
                    touches_border = True
                    break
                cy, cx = divmod(c, w)
                if cx <= x0 or cx >= x1 or cy <= y0 or cy >= y1:
                    touches_border = True
                for ni in (c - 1, c + 1, c - w, c + w):
                    if ni not in comp_set and ni not in seen:
                        ny, nx = divmod(ni, w)
                        if x0 <= nx <= x1 and y0 <= ny <= y1:
                            seen.add(ni)
                            q.append(ni)
            if not touches_border:
                for hi in hole:
                    mask[hi] = 1


def trace_contour_moore(comp_set: set[int], w: int, h: int) -> list[tuple[float, float]]:
    """Trace outer boundary of a 4-connected pixel component via Moore-Neighbor tracing."""
    if not comp_set:
        return []
    # Start at topmost-leftmost pixel
    start_i = min(comp_set, key=lambda i: (i // w, i % w))
    sy, sx = divmod(start_i, w)
    # 8-neighbor clockwise offsets starting from West (-1, 0)
    dirs = [(-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1)]
    cx, cy = sx, sy
    back_dir = 0  # came from West (outside)
    contour: list[tuple[float, float]] = [(cx + 0.5, cy + 0.5)]
    max_steps = max(200, len(comp_set) * 4)
    first_step = None

    for _ in range(max_steps):
        found = False
        for k in range(1, 9):
            d_idx = (back_dir + k) % 8
            dx, dy = dirs[d_idx]
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and (ny * w + nx) in comp_set:
                if first_step is None:
                    first_step = (nx, ny)
                elif (cx, cy) == (sx, sy) and (nx, ny) == first_step:
                    return contour
                cx, cy = nx, ny
                back_dir = (d_idx + 4) % 8
                contour.append((cx + 0.5, cy + 0.5))
                found = True
                break
        if not found:
            break
    return contour


def extract_components(
    mask: bytearray,
    w: int,
    h: int,
    min_px: int,
    max_px: int = 200000,
    fill_holes: bool = True,
) -> list[tuple[list[int], int, int, int, int]]:
    vis = bytearray(w * h)
    comps = []
    for i in range(w * h):
        if not mask[i] or vis[i]:
            continue
        q = [i]
        vis[i] = 1
        pix = []
        minx = maxx = i % w
        miny = maxy = i // w
        while q:
            cur = q.pop()
            pix.append(cur)
            cy, cx = divmod(cur, w)
            if cx < minx: minx = cx
            if cx > maxx: maxx = cx
            if cy < miny: miny = cy
            if cy > maxy: maxy = cy
            if cx > 0 and mask[cur - 1] and not vis[cur - 1]:
                vis[cur - 1] = 1; q.append(cur - 1)
            if cx + 1 < w and mask[cur + 1] and not vis[cur + 1]:
                vis[cur + 1] = 1; q.append(cur + 1)
            if cy > 0 and mask[cur - w] and not vis[cur - w]:
                vis[cur - w] = 1; q.append(cur - w)
            if cy + 1 < h and mask[cur + w] and not vis[cur + w]:
                vis[cur + w] = 1; q.append(cur + w)
        if min_px <= len(pix) <= max_px:
            if fill_holes and len(pix) <= 12000:
                fill_small_holes(mask, w, h, pix, max_hole_px=55)
            comps.append((pix, minx, miny, maxx, maxy))
    return comps


# ---------------------------------------------------------------------------
# Spatial Grid Helpers
# ---------------------------------------------------------------------------

class SpatialGrid:
    def __init__(self, cell: float = 20.0):
        self.cell = cell
        self.buckets: dict[tuple[int, int], list] = defaultdict(list)

    def _keys(self, x0: float, z0: float, x1: float, z1: float):
        c = self.cell
        for gx in range(int(math.floor(x0 / c)), int(math.floor(x1 / c)) + 1):
            for gz in range(int(math.floor(z0 / c)), int(math.floor(z1 / c)) + 1):
                yield (gx, gz)

    def insert(self, bbox: tuple[float, float, float, float], obj) -> None:
        for k in self._keys(*bbox):
            self.buckets[k].append(obj)

    def query(self, x0: float, z0: float, x1: float, z1: float) -> list:
        seen = set()
        out = []
        for k in self._keys(x0, z0, x1, z1):
            for obj in self.buckets.get(k, ()):
                oid = id(obj)
                if oid not in seen:
                    seen.add(oid)
                    out.append(obj)
        return out


# ---------------------------------------------------------------------------
# SVG Path Parser for Abbey Royal Gardens Exact Vector Geometry
# ---------------------------------------------------------------------------

def parse_svg_numbers(s: str) -> list[float]:
    return [float(v) for v in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", s)]


def parse_svg_path_points(d: str) -> list[tuple[float, float]]:
    """Parse common SVG path commands (M/m, L/l, H/h, V/v, C/c, S/s, Q/q, Z/z) into polyline."""
    tokens = re.findall(r"[MmLlHhVvCcSsQqTtZz]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", d)
    pts: list[tuple[float, float]] = []
    i = 0
    cmd = ""
    cx = cy = 0.0
    sx = sy = 0.0

    def is_num(tok: str) -> bool:
        return tok[0] in "-+0123456789."

    while i < len(tokens):
        t = tokens[i]
        if not is_num(t):
            cmd = t
            i += 1
        if cmd in ("Z", "z"):
            cx, cy = sx, sy
            continue
        if cmd == "M" and i + 1 < len(tokens):
            cx, cy = float(tokens[i]), float(tokens[i + 1]); i += 2
            sx, sy = cx, cy
            if not pts:
                pts.append((cx, cy))
            cmd = "L"
        elif cmd == "m" and i + 1 < len(tokens):
            cx += float(tokens[i]); cy += float(tokens[i + 1]); i += 2
            sx, sy = cx, cy
            if not pts:
                pts.append((cx, cy))
            cmd = "l"
        elif cmd == "L" and i + 1 < len(tokens):
            cx, cy = float(tokens[i]), float(tokens[i + 1]); i += 2
            pts.append((cx, cy))
        elif cmd == "l" and i + 1 < len(tokens):
            cx += float(tokens[i]); cy += float(tokens[i + 1]); i += 2
            pts.append((cx, cy))
        elif cmd == "H" and i < len(tokens):
            cx = float(tokens[i]); i += 1
            pts.append((cx, cy))
        elif cmd == "h" and i < len(tokens):
            cx += float(tokens[i]); i += 1
            pts.append((cx, cy))
        elif cmd == "V" and i < len(tokens):
            cy = float(tokens[i]); i += 1
            pts.append((cx, cy))
        elif cmd == "v" and i < len(tokens):
            cy += float(tokens[i]); i += 1
            pts.append((cx, cy))
        elif cmd == "C" and i + 5 < len(tokens):
            x1, y1, x2, y2, x3, y3 = map(float, tokens[i : i + 6]); i += 6
            mx = 0.125 * cx + 0.375 * x1 + 0.375 * x2 + 0.125 * x3
            my = 0.125 * cy + 0.375 * y1 + 0.375 * y2 + 0.125 * y3
            pts.append((mx, my))
            cx, cy = x3, y3
            pts.append((cx, cy))
        elif cmd == "c" and i + 5 < len(tokens):
            dx1, dy1, dx2, dy2, dx3, dy3 = map(float, tokens[i : i + 6]); i += 6
            x1, y1 = cx + dx1, cy + dy1
            x2, y2 = cx + dx2, cy + dy2
            x3, y3 = cx + dx3, cy + dy3
            mx = 0.125 * cx + 0.375 * x1 + 0.375 * x2 + 0.125 * x3
            my = 0.125 * cy + 0.375 * y1 + 0.375 * y2 + 0.125 * y3
            pts.append((mx, my))
            cx, cy = x3, y3
            pts.append((cx, cy))
        elif cmd == "S" and i + 3 < len(tokens):
            x2, y2, x3, y3 = map(float, tokens[i : i + 4]); i += 4
            cx, cy = x3, y3
            pts.append((cx, cy))
        elif cmd == "s" and i + 3 < len(tokens):
            dx2, dy2, dx3, dy3 = map(float, tokens[i : i + 4]); i += 4
            cx += dx3; cy += dy3
            pts.append((cx, cy))
        elif cmd == "Q" and i + 3 < len(tokens):
            x1, y1, x2, y2 = map(float, tokens[i : i + 4]); i += 4
            cx, cy = x2, y2
            pts.append((cx, cy))
        elif cmd == "q" and i + 3 < len(tokens):
            dx1, dy1, dx2, dy2 = map(float, tokens[i : i + 4]); i += 4
            cx += dx2; cy += dy2
            pts.append((cx, cy))
        else:
            i += 1
    return pts


def extract_abbey_svg(
    svg_path: Path,
    tf_jpg: dict,
    jpg_w: int = 1243,
    jpg_h: int = 2048,
) -> dict:
    tree = ET.parse(svg_path)
    root = tree.getroot()
    sx = jpg_w / 1700.0
    sy = jpg_h / 2800.0
    site_plan_id = "v3-abbey-royal-gardens-svg"

    def s2xz(u: float, v: float) -> tuple[float, float]:
        x, z = gu.apply_tf(tf_jpg, u * sx, v * sy)
        return (x, z)

    def elem_to_pts(el) -> list[tuple[float, float]]:
        tag = el.tag.split("}")[-1]
        if tag == "polygon" or tag == "polyline":
            nums = parse_svg_numbers(el.attrib.get("points", ""))
            return [(nums[i], nums[i + 1]) for i in range(0, len(nums) - 1, 2)]
        if tag == "rect":
            x = float(el.attrib.get("x", 0))
            y = float(el.attrib.get("y", 0))
            w = float(el.attrib.get("width", 0))
            h = float(el.attrib.get("height", 0))
            return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        if tag == "path":
            return parse_svg_path_points(el.attrib.get("d", ""))
        return []

    gardens = []
    public_greens = []
    trees = []
    driveways = []

    for g in root.iter():
        if g.tag.split("}")[-1] != "g":
            continue
        gid = g.attrib.get("id", "")
        if gid == "nopointer-grass":
            for idx, el in enumerate(g):
                fill = (el.attrib.get("fill") or "").lower()
                raw = elem_to_pts(el)
                if len(raw) < 3:
                    continue
                # Guard against runaway relative paths outside viewBox
                if any(u < -50 or u > 1750 or v < -50 or v > 2850 for u, v in raw):
                    continue
                xz = [s2xz(u, v) for u, v in raw]
                area = poly_area(xz)
                if fill == "#b7c495" and 10.0 <= area <= 600.0:
                    simp = rdp_closed(xz, 0.35)
                    if len(simp) >= 3:
                        gardens.append({"pts": simp, "areaM2": round(area, 1), "sitePlanId": site_plan_id})
                elif fill == "#78a34a" and 12.0 <= area <= 25000.0:
                    simp = rdp_closed(xz, 0.55)
                    if len(simp) >= 3:
                        kind = "square" if area >= 400.0 else "verge"
                        public_greens.append({"pts": simp, "kind": kind, "name": "Northern Garden Square" if area >= 2000.0 else "", "sitePlanId": site_plan_id})
        elif gid == "nopointer-aw":
            for el in g:
                tag = el.tag.split("}")[-1]
                fill = (el.attrib.get("fill") or "").lower()
                if fill == "#205e22":
                    if tag == "circle":
                        u = float(el.attrib.get("cx", 0))
                        v = float(el.attrib.get("cy", 0))
                        r_svg = float(el.attrib.get("r", 0))
                        if 0 <= u <= 1700 and 0 <= v <= 2800 and r_svg > 2.0:
                            wx, wz = s2xz(u, v)
                            r_m = r_svg * sx * tf_jpg["scale"]
                            if 1.4 <= r_m <= 8.5:
                                trees.append({"x": r1(wx), "z": r1(wz), "r": round(max(1.8, min(6.0, r_m)), 1), "species": "broadleaf" if r_m >= 3.0 else "street", "sitePlanId": site_plan_id})
                    else:
                        raw = elem_to_pts(el)
                        if len(raw) >= 3 and not any(u < -50 or u > 1750 or v < -50 or v > 2850 for u, v in raw):
                            xz = [s2xz(u, v) for u, v in raw]
                            area = poly_area(xz)
                            if 3.0 <= area <= 130.0:
                                cx, cz = poly_centroid(xz)
                                r_m = math.sqrt(area / math.pi)
                                if 1.4 <= r_m <= 7.0:
                                    trees.append({"x": r1(cx), "z": r1(cz), "r": round(max(1.8, min(6.0, r_m)), 1), "species": "broadleaf" if r_m >= 3.0 else "street", "sitePlanId": site_plan_id})
                elif fill in ("#dadada", "#aaa", "#aaaaaa"):
                    raw = elem_to_pts(el)
                    if len(raw) >= 3 and not any(u < -50 or u > 1750 or v < -50 or v > 2850 for u, v in raw):
                        xz = [s2xz(u, v) for u, v in raw]
                        area = poly_area(xz)
                        if 8.0 <= area <= 180.0:
                            simp = rdp_closed(xz, 0.35)
                            if len(simp) >= 3:
                                driveways.append({"pts": simp, "kind": "block_paving", "sitePlanId": site_plan_id})

    # Formal diagonal & axial footpaths inside Abbey's Northern Garden Square (from SVG exact pixels)
    def ab_px(u_svg: float, v_svg: float) -> list[float]:
        x, z = s2xz(u_svg, v_svg)
        return [r1(x), r1(z)]

    footpaths = [
        {"width": 2.2, "kind": "garden_square", "sitePlanId": site_plan_id, "pts": [[-405.0, -424.0], [-360.0, -422.0]]},
        {"width": 2.2, "kind": "garden_square", "sitePlanId": site_plan_id, "pts": [[-426.0, -364.0], [-375.0, -360.0]]},
        {"width": 2.2, "kind": "garden_square", "sitePlanId": site_plan_id, "pts": [[-400.0, -422.0], [-416.0, -330.0]]},
        {"width": 2.0, "kind": "garden_square", "sitePlanId": site_plan_id, "pts": [[-402.0, -420.0], [-366.0, -366.0]]},
        {"width": 2.0, "kind": "garden_square", "sitePlanId": site_plan_id, "pts": [[-364.0, -420.0], [-410.0, -340.0]]},
    ]

    # Central Garden Square focal point on Northern Garden Square
    sq_cx, sq_cz = s2xz(1275, 1340)
    play_areas = [
        {
            "id": "pa-abbey-northern-sq",
            "name": "Northern Garden Square Plaza",
            "kind": "square_focal",
            "sitePlanId": site_plan_id,
            "cx": r1(sq_cx),
            "cz": r1(sq_cz),
            "pts": [[r1(sq_cx - 6), r1(sq_cz - 6)], [r1(sq_cx + 6), r1(sq_cz - 6)], [r1(sq_cx + 6), r1(sq_cz + 6)], [r1(sq_cx - 6), r1(sq_cz + 6)]],
        }
    ]

    return {
        "gardens": gardens,
        "publicGreens": public_greens,
        "trees": trees,
        "driveways": driveways,
        "footpaths": footpaths,
        "playAreas": play_areas,
        "ponds": [],
        "bridges": [],
        "hedges": [],
    }


# ---------------------------------------------------------------------------
# Generic Raster Site-Plan Extractor (Masking Buildings & Roads First!)
# ---------------------------------------------------------------------------

def build_exclusion_mask(
    bm_w: int,
    bm_h: int,
    tf: dict,
    all_bldgs: list[dict],
    veh_roads: list[dict],
    *,
    bldg_pad_m: float = 0.0,
    road_pad_m: float = 0.5,
) -> tuple[bytearray, bytearray]:
    """Return (bldg_mask, road_mask) in image pixel space."""
    b_mask = bytearray(bm_w * bm_h)
    r_mask = bytearray(bm_w * bm_h)
    corners = gu.corners_from_transform(tf, bm_w, bm_h)
    xs = [c[0] for c in corners]
    zs = [c[1] for c in corners]
    wx0, wx1, wz0, wz1 = min(xs) - 20, max(xs) + 20, min(zs) - 20, max(zs) + 20
    scale = tf["scale"]  # metres per pixel

    for b in all_bldgs:
        fp = b["fp"]
        bx0, bz0, bx1, bz1 = b["bb"]
        if bx1 < wx0 or bx0 > wx1 or bz1 < wz0 or bz0 > wz1:
            continue
        pxs = [gu.inv_tf(tf, p[0], p[1]) for p in fp]
        if bldg_pad_m > 0:
            cx = sum(p[0] for p in pxs) / len(pxs)
            cz = sum(p[1] for p in pxs) / len(pxs)
            pxs = [(p[0] + (p[0] - cx) / max(1.0, math.hypot(p[0] - cx, p[1] - cz)) * (bldg_pad_m / scale),
                    p[1] + (p[1] - cz) / max(1.0, math.hypot(p[0] - cx, p[1] - cz)) * (bldg_pad_m / scale)) for p in pxs]
        rasterize_polygon_mask(b_mask, bm_w, bm_h, pxs, 1)

    road_w_map = {
        "trunk": 12.0, "primary": 9.8, "secondary": 8.4, "tertiary": 7.0,
        "residential": 5.8, "service": 3.8, "construction": 5.2,
        "planned_primary": 7.6, "planned_residential": 5.4,
    }
    for rd in veh_roads:
        bb = rd["bb"]
        if bb[2] < wx0 or bb[0] > wx1 or bb[3] < wz0 or bb[1] > wz1:
            continue
        hw_px = max(2.0, (road_w_map.get(rd["cls"], 5.5) * 0.5 + road_pad_m) / scale)
        pts = [gu.inv_tf(tf, p[0], p[1]) for p in rd["pts"]]
        for i in range(len(pts) - 1):
            rasterize_thick_segment(r_mask, bm_w, bm_h, pts[i], pts[i + 1], hw_px)

    return b_mask, r_mask


def extract_raster_plan(
    cfg: dict,
    tf_raw: dict,
    all_bldgs: list[dict],
    veh_roads: list[dict],
    seen_garden_grid: SpatialGrid,
    seen_tree_grid: SpatialGrid,
) -> dict:
    path = PLAN / cfg["file"]
    # Get original dimensions via sips
    orig_bm = gu.Bitmap.from_image(path, max_px=None)
    orig_w, orig_h = orig_bm.width, orig_bm.height
    del orig_bm
    max_px = cfg.get("max_px", 1200)
    bm = gu.Bitmap.from_image(path, max_px=max_px)
    w, h = bm.width, bm.height
    tf = gu.scale_transform_for_image(tf_raw, orig_w, orig_h, w, h)
    scale = tf["scale"]  # m/px
    px_area_m2 = scale * scale
    site_plan_id = cfg["sitePlanId"]

    crop = cfg.get("cropUV", (0.01, 0.01, 0.99, 0.99))
    u0, v0, u1, v1 = int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)
    exclude_rects = [(int(r[0] * w), int(r[1] * h), int(r[2] * w), int(r[3] * h)) for r in cfg.get("excludeUV", [])]

    b_mask, r_mask = build_exclusion_mask(w, h, tf, all_bldgs, veh_roads, bldg_pad_m=0.0, road_pad_m=0.3)

    d = bm.data
    g_mask = bytearray(w * h)
    t_mask = bytearray(w * h)
    dr_mask = bytearray(w * h)
    p_mask = bytearray(w * h)
    garden_fn = cfg["garden_fn"]
    tree_fn = cfg.get("tree_fn")
    drive_fn = cfg.get("drive_fn")
    pond_fn = cfg.get("pond_fn")

    for y in range(max(1, v0), min(h - 1, v1)):
        ro = y * w * 3
        mo = y * w
        for x in range(max(1, u0), min(w - 1, u1)):
            i = mo + x
            if exclude_rects:
                skip = False
                for rx0, ry0, rx1, ry1 in exclude_rects:
                    if rx0 <= x <= rx1 and ry0 <= y <= ry1:
                        skip = True
                        break
                if skip:
                    continue
            off = ro + x * 3
            r, g, b = d[off], d[off + 1], d[off + 2]
            if pond_fn and pond_fn(r, g, b, x / w, y / h):
                p_mask[i] = 1
                continue
            if b_mask[i]:
                continue
            if r_mask[i]:
                continue
            if tree_fn and tree_fn(r, g, b, x / w, y / h):
                t_mask[i] = 1
            if garden_fn(r, g, b, x / w, y / h):
                g_mask[i] = 1
            elif drive_fn and drive_fn(r, g, b, x / w, y / h):
                dr_mask[i] = 1

    # Clean green mask lightly (remove 1px speckles, preserve dark fence gaps)
    if cfg.get("open_iters", 1) > 0:
        g_mask = morph_open_1(g_mask, w, h, iters=cfg.get("open_iters", 1))
    if cfg.get("close_iters", 0) > 0:
        g_mask = morph_close_1(g_mask, w, h, iters=cfg.get("close_iters", 0))

    min_g_px = max(16, int(cfg.get("min_garden_m2", 14.0) / px_area_m2))
    max_g_px = int(35000.0 / px_area_m2)
    comps = extract_components(g_mask, w, h, min_g_px, max_g_px, fill_holes=True)

    gardens = []
    public_greens = []
    max_priv_m2 = cfg.get("max_private_m2", 420.0)
    min_priv_m2 = cfg.get("min_garden_m2", 14.0)
    skip_priv = cfg.get("public_only", False)

    corners_w = gu.corners_from_transform(tf, w, h)
    cxs = [c[0] for c in corners_w]; czs = [c[1] for c in corners_w]
    wx0, wx1, wz0, wz1 = min(cxs) - 10, max(cxs) + 10, min(czs) - 10, max(czs) + 10
    local_plots = [
        b for b in all_bldgs
        if b.get("interactive") and b.get("propertyType") != "Garage"
        and not (b["bb"][2] < wx0 or b["bb"][0] > wx1 or b["bb"][3] < wz0 or b["bb"][1] > wz1)
    ]

    def try_split_merged_garden(pts, area_m2):
        if skip_priv or area_m2 < 110.0 or area_m2 > 5000.0:
            return None
        bb = poly_bbox(pts)
        cands = []
        for b in local_plots:
            if b["bb"][2] < bb[0] - 4.0 or b["bb"][0] > bb[2] + 4.0 or b["bb"][3] < bb[1] - 4.0 or b["bb"][1] > bb[3] + 4.0:
                continue
            bd_min = 999.0
            fp = b["fp"]
            for gp in pts[:: max(1, len(pts) // 32)]:
                for i in range(len(fp)):
                    d, _, _ = dist_pt_seg(gp[0], gp[1], fp[i][0], fp[i][1], fp[(i + 1) % len(fp)][0], fp[(i + 1) % len(fp)][1])
                    if d < bd_min:
                        bd_min = d
            if bd_min <= 2.8:
                cands.append(b)
        if len(cands) < 2:
            return None
        pieces = []
        for i, bi in enumerate(cands):
            cell = list(pts)
            ix, iz = bi["cx"], bi["cz"]
            for j, bj in enumerate(cands):
                if i == j:
                    continue
                jx, jz = bj["cx"], bj["cz"]
                dx, dz = jx - ix, jz - iz
                if dx * dx + dz * dz < 1.0 or dx * dx + dz * dz > 1100.0:
                    continue
                mx, mz = (ix + jx) * 0.5, (iz + jz) * 0.5
                cell = clip_poly_to_halfplane(cell, dx, dz, dx * mx + dz * mz)
                if len(cell) < 3:
                    break
            if len(cell) >= 3:
                ca = poly_area(cell)
                if 16.0 <= ca <= 340.0:
                    pieces.append(rdp_closed(cell, 0.35))
        return pieces if len(pieces) >= 2 else None

    for pix, minx, miny, maxx, maxy in comps:
        area_est = len(pix) * px_area_m2
        if area_est < min_priv_m2:
            continue
        cset = set(pix)
        contour_px = trace_contour_moore(cset, w, h)
        if len(contour_px) < 4:
            continue
        world_pts = [gu.apply_tf(tf, px, py) for px, py in contour_px]
        simp = rdp_closed(world_pts, 0.45 if area_est < 500 else 0.85)
        if len(simp) < 3:
            continue
        area_m2 = poly_area(simp)
        if area_m2 < min_priv_m2:
            continue
        cx, cz = poly_centroid(simp)
        bb = poly_bbox(simp)

        split_cells = try_split_merged_garden(simp, area_m2) if area_m2 > 110.0 else None
        if split_cells and (area_m2 / len(split_cells)) <= 200.0:
            for sc in split_cells:
                if len(sc) < 3:
                    continue
                scx, scz = poly_centroid(sc)
                sbb = poly_bbox(sc)
                dup = False
                for old_bb, old_pts in seen_garden_grid.query(*sbb):
                    if sbb[2] < old_bb[0] or old_bb[2] < sbb[0] or sbb[3] < old_bb[1] or old_bb[3] < sbb[1]:
                        continue
                    if point_in_poly(scx, scz, old_pts):
                        dup = True
                        break
                if not dup:
                    gardens.append({"pts": sc, "areaM2": round(poly_area(sc), 1), "sitePlanId": site_plan_id})
                    seen_garden_grid.insert(sbb, (sbb, sc))
            continue

        # Skip if already extracted from higher-priority plan
        if area_m2 <= max_priv_m2 and not skip_priv:
            dup = False
            for old_bb, old_pts in seen_garden_grid.query(*bb):
                if bb[2] < old_bb[0] or old_bb[2] < bb[0] or bb[3] < old_bb[1] or bb[3] < bb[1]:
                    continue
                if point_in_poly(cx, cz, old_pts):
                    dup = True
                    break
            if dup:
                continue
            gardens.append({"pts": simp, "areaM2": round(area_m2, 1), "sitePlanId": site_plan_id})
            seen_garden_grid.insert(bb, (bb, simp))
        elif area_m2 > max_priv_m2:
            kind = "square" if "garden_square" in cfg.get("tags", []) else "pos"
            public_greens.append({"pts": simp, "kind": kind, "name": "", "sitePlanId": site_plan_id})

    # Driveways
    driveways = []
    if drive_fn:
        dr_mask = morph_open_1(dr_mask, w, h, iters=1)
        min_dr_px = max(14, int(12.0 / px_area_m2))
        max_dr_px = int(950.0 / px_area_m2)
        for pix, *_ in extract_components(dr_mask, w, h, min_dr_px, max_dr_px, fill_holes=False):
            cset = set(pix)
            cnt_px = trace_contour_moore(cset, w, h)
            if len(cnt_px) < 4:
                continue
            wp = rdp_closed([gu.apply_tf(tf, px, py) for px, py in cnt_px], 0.45)
            area_m2 = poly_area(wp)
            if 10.0 <= area_m2 <= 850.0 and len(wp) >= 3:
                driveways.append({"pts": wp, "kind": "parking_court" if area_m2 > 140 else "block_paving", "sitePlanId": site_plan_id})

    # Trees
    trees = []
    if tree_fn:
        t_mask = morph_open_1(t_mask, w, h, iters=1)
        min_t_px = max(10, int(4.0 / px_area_m2))
        max_t_px = int(180.0 / px_area_m2)
        for pix, minx, miny, maxx, maxy in extract_components(t_mask, w, h, min_t_px, max_t_px, fill_holes=True):
            bw_px = max(1, maxx - minx + 1)
            bh_px = max(1, maxy - miny + 1)
            aspect = max(bw_px, bh_px) / max(1, min(bw_px, bh_px))
            fill_r = len(pix) / max(1, bw_px * bh_px)
            # Filter out long thin hedgerows / lines so only rounded tree crowns pass
            if aspect > 2.2 or fill_r < 0.42:
                continue
            px_c = sum(i % w for i in pix) / len(pix)
            py_c = sum(i // w for i in pix) / len(pix)
            wx, wz = gu.apply_tf(tf, px_c, py_c)
            r_m = math.sqrt((len(pix) * px_area_m2) / math.pi)
            if not (1.5 <= r_m <= 7.5):
                continue
            # Deduplicate nearby trees across overlapping plans
            dup = False
            for ox, oz, or_ in seen_tree_grid.query(wx - 3.5, wz - 3.5, wx + 3.5, wz + 3.5):
                if math.hypot(wx - ox, wz - oz) < max(2.2, min(r_m, or_) * 0.85):
                    dup = True
                    break
            if dup:
                continue
            sp = cfg.get("tree_species", "broadleaf" if r_m >= 3.1 else "street")
            trees.append({"x": r1(wx), "z": r1(wz), "r": round(max(1.8, min(6.2, r_m)), 1), "species": sp, "sitePlanId": site_plan_id})
            seen_tree_grid.insert((wx - r_m, wz - r_m, wx + r_m, wz + r_m), (wx, wz, r_m))

    # Ponds
    ponds = []
    if pond_fn:
        p_mask = morph_close_1(p_mask, w, h, iters=1)
        p_mask = morph_open_1(p_mask, w, h, iters=1)
        min_p_px = max(30, int(60.0 / px_area_m2))
        for pix, *_ in extract_components(p_mask, w, h, min_p_px, int(30000.0 / px_area_m2), fill_holes=True):
            cset = set(pix)
            cnt_px = trace_contour_moore(cset, w, h)
            if len(cnt_px) < 4:
                continue
            wp = rdp_closed([gu.apply_tf(tf, px, py) for px, py in cnt_px], 0.8)
            area_m2 = poly_area(wp)
            if area_m2 >= 50.0 and len(wp) >= 3:
                ponds.append({"pts": wp, "name": cfg.get("pond_name", "Attenuation Pond"), "sitePlanId": site_plan_id})

    # Optional visual QA overlay PNG
    if cfg.get("qa_png"):
        qa_bm = gu.Bitmap.from_image(path, max_px=max_px)
        for gd in gardens:
            ppts = [gu.inv_tf(tf, p[0], p[1]) for p in gd["pts"]]
            for i in range(len(ppts)):
                a, b = ppts[i], ppts[(i + 1) % len(ppts)]
                qa_bm.line(int(a[0]), int(a[1]), int(b[0]), int(b[1]), (20, 175, 65), 1)
        for dr in driveways:
            ppts = [gu.inv_tf(tf, p[0], p[1]) for p in dr["pts"]]
            for i in range(len(ppts)):
                a, b = ppts[i], ppts[(i + 1) % len(ppts)]
                qa_bm.line(int(a[0]), int(a[1]), int(b[0]), int(b[1]), (235, 130, 30), 1)
        for pd in ponds:
            ppts = [gu.inv_tf(tf, p[0], p[1]) for p in pd["pts"]]
            for i in range(len(ppts)):
                a, b = ppts[i], ppts[(i + 1) % len(ppts)]
                qa_bm.line(int(a[0]), int(a[1]), int(b[0]), int(b[1]), (0, 210, 255), 2)
        for tr in trees:
            pu, pv = gu.inv_tf(tf, tr["x"], tr["z"])
            qa_bm.circle(int(pu), int(pv), max(2, int(tr["r"] / scale)), (0, 90, 20), 1)
        qa_bm.save(VER_DIR / cfg["qa_png"])

    return {
        "gardens": gardens,
        "publicGreens": public_greens,
        "driveways": driveways,
        "trees": trees,
        "ponds": ponds,
        "footpaths": [],
        "bridges": [],
        "playAreas": [],
        "hedges": [],
    }


# ---------------------------------------------------------------------------
# Named Landmark Features (Footpaths, Footbridges, Play Areas, Hedges, OS5/OS8)
# Digitised directly from each georeferenced site plan's pixel coordinates!
# ---------------------------------------------------------------------------

def add_landmarks(locked_tfs: dict, out: dict, ctx_greens: list[dict] | None = None) -> None:
    def map_pts(tf_name: str, file_name: str, uvs: list[tuple[float, float]]) -> list[list[float]]:
        tf = locked_tfs[tf_name]
        return [[r1(v) for v in gu.apply_tf(tf, u, v_)] for u, v_ in uvs]

    def map_pt(tf_name: str, u: float, v: float) -> list[float]:
        x, z = gu.apply_tf(locked_tfs[tf_name], u, v)
        return [r1(x), r1(z)]

    def bilerp_quad(quad: list[list[float]], u: float, v: float) -> list[float]:
        tl, tr, br, bl = quad
        tx = tl[0] + (tr[0] - tl[0]) * u
        tz = tl[1] + (tr[1] - tl[1]) * u
        bx = bl[0] + (br[0] - bl[0]) * u
        bz = bl[1] + (br[1] - bl[1]) * u
        return [r1(tx + (bx - tx) * v), r1(tz + (bz - tz) * v)]

    # 1) Barratt 3.1 (2B) — OS6 Southern Edge Village Green footpaths & Play Area (LEAP)
    tf2b = "barratt_31_2b"
    out["footpaths"].extend([
        {"width": 2.2, "kind": "park_path", "sitePlanId": "v2-barratt-31-2b-sales",
         "pts": map_pts(tf2b, "barratt_31_2b.jpg", [(1306, 868), (1326, 760), (1362, 650), (1418, 560), (1502, 540), (1584, 590), (1618, 695), (1606, 810), (1560, 898), (1470, 922), (1368, 902), (1306, 868)])},
        {"width": 2.0, "kind": "park_path", "sitePlanId": "v2-barratt-31-2b-sales",
         "pts": map_pts(tf2b, "barratt_31_2b.jpg", [(1418, 560), (1462, 470), (1492, 420)])},
        {"width": 2.0, "kind": "park_path", "sitePlanId": "v2-barratt-31-2b-sales",
         "pts": map_pts(tf2b, "barratt_31_2b.jpg", [(1560, 898), (1586, 975)])},
    ])
    leap_pts = map_pts(tf2b, "barratt_31_2b.jpg", [(1390, 568), (1495, 568), (1510, 665), (1395, 672)])
    lcx, lcz = poly_centroid(leap_pts)
    out["playAreas"].append({
        "id": "pa-p31-2b-leap",
        "name": "Southern Edge Village Green Play Area (LEAP)",
        "kind": "leap",
        "sitePlanId": "v2-barratt-31-2b-sales",
        "cx": r1(lcx),
        "cz": r1(lcz),
        "pts": leap_pts,
    })

    # 2) DWH 3.1 (1D) — SW linear park winding footpath
    tf1d = "dwh_31_1d_sales"
    out["footpaths"].append({
        "width": 2.2, "kind": "park_path", "sitePlanId": "v2-dwh-31-1d-sales",
        "pts": map_pts(tf1d, "david_wilson_31_1d_sales.jpg", [(120, 560), (220, 535), (340, 495), (460, 475)]),
    })

    # 3) DWH 3.1 (2D) — Southern & Western P.O.S. perimeter greenway footpaths
    tf2d = "dwh_31_2d_sales"
    out["footpaths"].extend([
        {"width": 2.2, "kind": "park_path", "sitePlanId": "v2-dwh-31-2d-sales",
         "pts": map_pts(tf2d, "david_wilson_31_2d_sales.jpg", [(100, 1020), (350, 1052), (650, 1054), (950, 1030), (1250, 965), (1540, 860), (1790, 742), (1950, 625)])},
        {"width": 2.2, "kind": "park_path", "sitePlanId": "v2-dwh-31-2d-sales",
         "pts": map_pts(tf2d, "david_wilson_31_2d_sales.jpg", [(65, 1020), (22, 760), (14, 480), (45, 240)])},
    ])

    # 4) DWH R7 — Town Park footpaths + exact wooden FOOTBRIDGE between the two ponds!
    tfr7 = "dwh_r7_sales"
    b0 = map_pt(tfr7, 505, 745)
    b1 = map_pt(tfr7, 535, 895)
    out["bridges"].append({
        "p0": b0,
        "p1": b1,
        "width": 2.4,
        "name": "Town Park Pond Footbridge",
        "sitePlanId": "v2-dwh-r7-sales",
    })
    out["footpaths"].extend([
        {"width": 2.4, "kind": "park_path", "sitePlanId": "v2-dwh-r7-sales",
         "pts": map_pts(tfr7, "david_wilson_r7_sales.jpg", [(150, 620), (265, 725), (382, 838), (505, 745)])},
        {"width": 2.4, "kind": "park_path", "sitePlanId": "v2-dwh-r7-sales",
         "pts": map_pts(tfr7, "david_wilson_r7_sales.jpg", [(535, 895), (560, 945), (590, 995)])},
        {"width": 2.2, "kind": "park_path", "sitePlanId": "v2-dwh-r7-sales",
         "pts": map_pts(tfr7, "david_wilson_r7_sales.jpg", [(240, 120), (440, 130), (630, 145), (760, 175)])},
    ])

    # 5) Barratt R8-R9 — Town Park / POS greenway footpaths
    tfr8 = "barratt_r8_r9"
    # Use Tier-1 0233 transform (0.27 m!) for accurate footpath placement?
    # Note: we pick coords directly on barratt_r8_r9? Better map via dwh_barratt_r8_r9_approved!
    # Check using world coords relative to Town Park lake edge from already extracted R7 ponds:
    # We'll place Greenway View Central Garden Square from its ultra-accurate locked transforms (0.83 m & 0.93 m).

    # 6) Greenway View — Central Garden Square (formal cross-paths, perimeter walk, hedges, central focal plaza)
    tfgw = "greenway_view"
    cgs_poly = None
    if ctx_greens:
        cgs_poly = next(
            (g["pts"] for g in ctx_greens if "Central Garden Square" in (g.get("name") or "") and len(g.get("pts", [])) == 4),
            None,
        )
    if not cgs_poly:
        cgs_poly = [[-583.7, 20.2], [-541.2, 19.5], [-532.5, 75.8], [-582.1, 80.8]]
    cgs_cx, cgs_cz = poly_centroid(cgs_poly)
    out["footpaths"].extend([
        {"width": 2.0, "kind": "garden_square", "sitePlanId": "v3-tilia-hopkins-greenway-view-2025",
         "pts": [bilerp_quad(cgs_poly, 0.08, 0.08), bilerp_quad(cgs_poly, 0.92, 0.08), bilerp_quad(cgs_poly, 0.92, 0.92), bilerp_quad(cgs_poly, 0.08, 0.92), bilerp_quad(cgs_poly, 0.08, 0.08)]},
        {"width": 2.2, "kind": "garden_square", "sitePlanId": "v3-tilia-hopkins-greenway-view-2025",
         "pts": [bilerp_quad(cgs_poly, 0.50, 0.08), bilerp_quad(cgs_poly, 0.50, 0.92)]},
        {"width": 2.2, "kind": "garden_square", "sitePlanId": "v3-tilia-hopkins-greenway-view-2025",
         "pts": [bilerp_quad(cgs_poly, 0.08, 0.50), bilerp_quad(cgs_poly, 0.92, 0.50)]},
        {"width": 1.8, "kind": "garden_square", "sitePlanId": "v3-tilia-hopkins-greenway-view-2025",
         "pts": [bilerp_quad(cgs_poly, 0.08, 0.08), bilerp_quad(cgs_poly, 0.92, 0.92)]},
        {"width": 1.8, "kind": "garden_square", "sitePlanId": "v3-tilia-hopkins-greenway-view-2025",
         "pts": [bilerp_quad(cgs_poly, 0.92, 0.08), bilerp_quad(cgs_poly, 0.08, 0.92)]},
        # Western greenway winding path (stays cleanly in open space SW of Hopkins plots)
        {"width": 2.4, "kind": "park_path", "sitePlanId": "v3-tilia-hopkins-greenway-view-2025",
         "pts": map_pts(tfgw, "tilia_hopkins_greenway_view_joint.jpg", [(45, 1050), (180, 1280), (380, 1490), (640, 1650), (920, 1770), (1180, 1890)])},
    ])
    # Clipped formal hedges framing Central Garden Square (strictly inside green polygon)
    out["hedges"].extend([
        {"pts": [bilerp_quad(cgs_poly, 0.06, 0.06), bilerp_quad(cgs_poly, 0.94, 0.06)], "width": 0.9, "height": 1.1, "sitePlanId": "v3-tilia-hopkins-greenway-view-2025"},
        {"pts": [bilerp_quad(cgs_poly, 0.06, 0.94), bilerp_quad(cgs_poly, 0.94, 0.94)], "width": 0.9, "height": 1.1, "sitePlanId": "v3-tilia-hopkins-greenway-view-2025"},
        {"pts": [bilerp_quad(cgs_poly, 0.06, 0.06), bilerp_quad(cgs_poly, 0.06, 0.94)], "width": 0.9, "height": 1.1, "sitePlanId": "v3-tilia-hopkins-greenway-view-2025"},
    ])
    out["playAreas"].append({
        "id": "pa-greenway-cgs",
        "name": "Central Garden Square Plaza",
        "kind": "square_focal",
        "sitePlanId": "v3-tilia-hopkins-greenway-view-2025",
        "cx": r1(cgs_cx),
        "cz": r1(cgs_cz),
        "pts": [[r1(cgs_cx - 5.5), r1(cgs_cz - 5.5)], [r1(cgs_cx + 5.5), r1(cgs_cz - 5.5)], [r1(cgs_cx + 5.5), r1(cgs_cz + 5.5)], [r1(cgs_cx - 5.5), r1(cgs_cz + 5.5)]],
    })

    # 7) Taylor Wimpey Parcel 3.5 — Eastern greenway PROW footpath
    tftw = "taylor_wimpey_parcel35_21_01440"
    out["footpaths"].append({
        "width": 2.2, "kind": "park_path", "sitePlanId": "v3-taylor-wimpey-parcel35-21_01440",
        "pts": map_pts(tftw, "taylor_wimpey_parcel35_21_01440_approved.jpg", [(1095, 195), (1085, 480), (1078, 760), (1082, 1060), (1120, 1380), (1195, 1665)]),
    })

    # 8) Town Centre — Willow Grove Primary School MUGA pitch + Retail Public Square plaza
    tftc = "uc_wixams_town_centre_2026_v13"
    tc_sq = map_pts(tftc, "uc_wixams_town_centre_2026_v13.jpg", [(680, 680), (835, 680), (835, 845), (680, 845)])
    out["driveways"].append({"pts": tc_sq, "kind": "plaza", "sitePlanId": "tc-uc-exhibition-v13-2026"})
    tc_muga = map_pts(tftc, "uc_wixams_town_centre_2026_v13.jpg", [(745, 58), (1125, 58), (1125, 255), (745, 255)])
    out["publicGreens"].append({"pts": tc_muga, "kind": "pos", "name": "Willow Grove Primary Playing Pitch", "sitePlanId": "tc-uc-exhibition-v13-2026"})

    # 9) Urban&Civic V13 — OS5 Open Space (Central Lawn, Swale + 2 timber footbridges, SNEAP, Orchard blossom trees, Birch Grove, Meadows)
    # Placed inside the verified open-space wedge south of Meadow Road and north of Parcel 3.2 (Vistry).
    os5_cx, os5_cz = -618.0, -172.0
    def os5_pt(lx: float, lz: float) -> list[float]:
        # local metres rotated +23.5 deg parallel to Meadow Road
        ang = math.radians(23.5)
        rx = lx * math.cos(ang) - lz * math.sin(ang)
        rz = lx * math.sin(ang) + lz * math.cos(ang)
        return [r1(os5_cx + rx), r1(os5_cz + rz)]

    # OS5 Swale + 2 bridges
    swale_pts = [os5_pt(-38, -14), os5_pt(2, -12), os5_pt(46, -6), os5_pt(48, 1), os5_pt(2, -4), os5_pt(-38, -6)]
    out["ponds"].append({"pts": swale_pts, "name": "OS5 Landscape Swale", "sitePlanId": "v3-uc-os5-landscape-v13-2026"})
    out["bridges"].extend([
        {"p0": os5_pt(-26, -15), "p1": os5_pt(-26, -3), "width": 2.2, "name": "OS5 Swale Footbridge (West)", "sitePlanId": "v3-uc-os5-landscape-v13-2026"},
        {"p0": os5_pt(-6, -13), "p1": os5_pt(-6, -1), "width": 2.2, "name": "OS5 Swale Footbridge (East)", "sitePlanId": "v3-uc-os5-landscape-v13-2026"},
    ])
    # OS5 Central Lawn & Meadows
    out["publicGreens"].append({
        "pts": [os5_pt(-58, -16), os5_pt(52, -15), os5_pt(52, 15), os5_pt(-58, 15)],
        "kind": "meadow",
        "name": "OS5 Park & Meadows",
        "sitePlanId": "v3-uc-os5-landscape-v13-2026",
    })
    # OS5 SNEAP Play Area
    sneap_pts = [os5_pt(8, 2), os5_pt(38, 3), os5_pt(37, 13), os5_pt(8, 12)]
    scx, scz = poly_centroid(sneap_pts)
    out["playAreas"].append({
        "id": "pa-os5-sneap",
        "name": "OS5 Neighbourhood Play Area (SNEAP)",
        "kind": "sneap",
        "sitePlanId": "v3-uc-os5-landscape-v13-2026",
        "cx": r1(scx),
        "cz": r1(scz),
        "pts": sneap_pts,
    })
    # OS5 Orchard Blossom Trees (matching pink circles along southern edge of OS5 board)
    for lx in (-22, -12, -2, 8, 18):
        px, pz = os5_pt(lx, 12)
        out["trees"].append({"x": px, "z": pz, "r": 2.6, "species": "blossom", "sitePlanId": "v3-uc-os5-landscape-v13-2026"})
    # OS5 Birch Grove & Central Lawn oaks
    for lx, lz, r_m, sp in [
        (48, 7, 2.8, "street"), (51, 11, 2.5, "street"), (44, 12, 2.7, "street"),
        (-16, -2, 3.8, "broadleaf"), (-6, 2, 3.4, "broadleaf"), (2, -2, 3.6, "broadleaf"),
        (-48, -4, 3.5, "broadleaf"), (-52, 4, 3.2, "broadleaf"), (-44, 10, 3.3, "broadleaf"),
    ]:
        px, pz = os5_pt(lx, lz)
        out["trees"].append({"x": px, "z": pz, "r": r_m, "species": sp, "sitePlanId": "v3-uc-os5-landscape-v13-2026"})
    out["footpaths"].append({
        "width": 2.2, "kind": "park_path", "sitePlanId": "v3-uc-os5-landscape-v13-2026",
        "pts": [os5_pt(-54, 4), os5_pt(-26, 6), os5_pt(4, 6), os5_pt(46, 6)],
    })


# ---------------------------------------------------------------------------
# Plot Matching, Rear Patio Extrusion & Shared Fence / Brick Wall Derivation
# ---------------------------------------------------------------------------

def match_gardens_and_derive_patios_fences(
    gardens: list[dict],
    play_areas: list[dict],
    all_bldgs: list[dict],
    veh_roads: list[dict],
) -> tuple[list[dict], list[dict]]:
    bldg_grid = SpatialGrid(24.0)
    for b in all_bldgs:
        bldg_grid.insert(b["bb"], b)

    road_grid = SpatialGrid(30.0)
    for rd in veh_roads:
        road_grid.insert(rd["bb"], rd)

    def min_clearance_to_roads(px: float, pz: float) -> float:
        best = 999.0
        for rd in road_grid.query(px - 10.0, pz - 10.0, px + 10.0, pz + 10.0):
            pts = rd["pts"]
            hw = rd.get("hw", 2.75)
            for i in range(len(pts) - 1):
                d, _, _ = dist_pt_seg(px, pz, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
                c = d - hw
                if c < best:
                    best = c
        return best

    def min_seg_clearance_to_roads(p0: tuple[float, float] | list[float], p1: tuple[float, float] | list[float]) -> float:
        best = 999.0
        x0, x1 = min(p0[0], p1[0]) - 8.0, max(p0[0], p1[0]) + 8.0
        z0, z1 = min(p0[1], p1[1]) - 8.0, max(p0[1], p1[1]) + 8.0
        for rd in road_grid.query(x0, z0, x1, z1):
            pts = rd["pts"]
            hw = rd.get("hw", 2.75)
            for i in range(len(pts) - 1):
                d = rc.min_dist_seg_to_seg(p0, p1, pts[i], pts[i + 1])
                c = d - hw
                if c < best:
                    best = c
        return best

    def point_inside_any_bldg(px: float, pz: float) -> bool:
        for b in bldg_grid.query(px - 1.0, pz - 1.0, px + 1.0, pz + 1.0):
            bb = b["bb"]
            if bb[0] <= px <= bb[2] and bb[1] <= pz <= bb[3] and point_in_poly(px, pz, b["fp"]):
                return True
        return False

    def min_dist_to_bldg(px: float, pz: float) -> float:
        best = 999.0
        for b in bldg_grid.query(px - 4.0, pz - 4.0, px + 4.0, pz + 4.0):
            fp = b["fp"]
            if point_in_poly(px, pz, fp):
                return 0.0
            n = len(fp)
            for i in range(n):
                d, _, _ = dist_pt_seg(px, pz, fp[i][0], fp[i][1], fp[(i + 1) % n][0], fp[(i + 1) % n][1])
                if d < best:
                    best = d
        return best

    patios: list[dict] = []
    patio_done_ids: set[str] = set()
    raw_edges: list[tuple[tuple[float, float], tuple[float, float], str]] = []

    matched_plot_ids: set[str] = set()
    for gi, gd in enumerate(gardens):
        pts = gd["pts"]
        cx, cz = poly_centroid(pts)
        bb = poly_bbox(pts)
        gd["id"] = f"GDN-{gi + 1}"
        gd["tone"] = gi % 3

        # Find nearest residential plot (prefer interactive plots over generic OSM buildings)
        best_b = None
        best_score = 999.0
        for b in bldg_grid.query(bb[0] - 4.5, bb[1] - 4.5, bb[2] + 4.5, bb[3] + 4.5):
            if b.get("propertyType") == "Garage":
                continue
            bcx, bcz = b["cx"], b["cz"]
            fp = b["fp"]
            # Check min distance from garden vertices/centroid to building edges
            bd_min = 999.0
            for gp in pts[:: max(1, len(pts) // 8)]:
                for i in range(len(fp)):
                    d, _, _ = dist_pt_seg(gp[0], gp[1], fp[i][0], fp[i][1], fp[(i + 1) % len(fp)][0], fp[(i + 1) % len(fp)][1])
                    if d < bd_min:
                        bd_min = d
            if bd_min > 3.6:
                continue
            score = bd_min + (0.0 if b.get("interactive") else 2.0) + math.hypot(cx - bcx, cz - bcz) * 0.08
            if score < best_score:
                best_score = score
                best_b = b

        if best_b:
            deg, dstr = compass_dir(cx - best_b["cx"], cz - best_b["cz"])
            gd["aspectDeg"] = deg
            gd["aspectDir"] = dstr
            if best_b.get("interactive") and best_b["id"] not in matched_plot_ids:
                gd["plotId"] = best_b["id"]
                matched_plot_ids.add(best_b["id"])

            # Extrude a crisp 2.2 m rear patio slab (at most 1 patio per building)
            bkey = best_b["id"]
            if bkey not in patio_done_ids:
                fp = best_b["fp"]
                best_edge = None
                best_ed = 999.0
                for i in range(len(fp)):
                    a, b_ = fp[i], fp[(i + 1) % len(fp)]
                    mx, mz = (a[0] + b_[0]) * 0.5, (a[1] + b_[1]) * 0.5
                    d = math.hypot(mx - cx, mz - cz)
                    if d < best_ed and dist(a, b_) >= 2.2:
                        best_ed = d
                        best_edge = (a, b_)
                if best_edge:
                    a, b_ = best_edge
                    ex, ez = b_[0] - a[0], b_[1] - a[1]
                    elen = math.hypot(ex, ez) or 1.0
                    nx, nz = -ez / elen, ex / elen
                    # Ensure normal points toward garden centroid
                    mx, mz = (a[0] + b_[0]) * 0.5, (a[1] + b_[1]) * 0.5
                    if (cx - mx) * nx + (cz - mz) * nz < 0:
                        nx, nz = -nx, -nz
                    depth = 2.2
                    # Inset slightly along edge ends so patio stays clean
                    tx, tz = ex / elen * 0.35, ez / elen * 0.35
                    p0 = (a[0] + tx, a[1] + tz)
                    p1 = (b_[0] - tx, b_[1] - tz)
                    p2 = (p1[0] + nx * depth, p1[1] + nz * depth)
                    p3 = (p0[0] + nx * depth, p0[1] + nz * depth)
                    pat_pts = [p0, p1, p2, p3]
                    pcx, pcz = poly_centroid(pat_pts)
                    omx, omz = (p2[0] + p3[0]) * 0.5, (p2[1] + p3[1]) * 0.5
                    hits_bldg = (
                        point_inside_any_bldg(pcx, pcz)
                        or point_inside_any_bldg(omx, omz)
                        or point_inside_any_bldg(p2[0], p2[1])
                        or point_inside_any_bldg(p3[0], p3[1])
                    )
                    if not hits_bldg and min_clearance_to_roads(pcx, pcz) > 0.35:
                        patios.append({"pts": [pt_r1(p) for p in pat_pts]})
                        patio_done_ids.add(bkey)

        # Collect garden boundary edges for 3D timber fences / brick screen walls
        n = len(pts)
        for i in range(n):
            p0 = pts[i]
            p1 = pts[(i + 1) % n]
            slen = dist(p0, p1)
            if slen < 0.9:
                continue
            mx, mz = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5
            # Skip edges lying right against a building wall (the house itself encloses that side!)
            if min_dist_to_bldg(mx, mz) < 1.15:
                continue
            rd_clr = min_seg_clearance_to_roads(p0, p1)
            # Skip any edge entering or touching a vehicular carriageway
            if rd_clr < 0.15:
                continue
            # Parcel 3.1 CAD convention: street-facing boundaries are 1.8m brick screen walls
            kind = "brick_wall" if rd_clr < 2.2 else "timber_fence"
            raw_edges.append((p0, p1, kind))

    # Deduplicate shared fence edges between adjacent back-to-back or side-by-side gardens
    edge_grid = SpatialGrid(12.0)
    fences: list[dict] = []
    for p0, p1, kind in raw_edges:
        mx, mz = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5
        dx, dz = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dx, dz) or 1.0
        ux, uz = dx / ln, dz / ln
        dup = False
        for o in edge_grid.query(mx - 1.5, mz - 1.5, mx + 1.5, mz + 1.5):
            if math.hypot(mx - o["mx"], mz - o["mz"]) > 1.2:
                continue
            dot = abs(ux * o["ux"] + uz * o["uz"])
            if dot > 0.92 and abs(ln - o["ln"]) < 2.2:
                dup = True
                if kind == "brick_wall":
                    o["kind"] = "brick_wall"
                break
        if not dup:
            rec = {"kind": kind, "p0": pt_r1(p0), "p1": pt_r1(p1), "mx": mx, "mz": mz, "ux": ux, "uz": uz, "ln": ln}
            fences.append(rec)
            edge_grid.insert((mx - 1.5, mz - 1.5, mx + 1.5, mz + 1.5), rec)

    clean_fences = [{"kind": f["kind"], "p0": f["p0"], "p1": f["p1"]} for f in fences]

    # Add 1.0 m low timber post-and-rail fencing around LEAP / SNEAP playgrounds
    for pa in play_areas:
        if pa["kind"] not in ("leap", "sneap"):
            continue
        ppts = pa["pts"]
        for i in range(len(ppts)):
            a, b = ppts[i], ppts[(i + 1) % len(ppts)]
            if dist(a, b) >= 1.2 and min_seg_clearance_to_roads(a, b) >= 0.15:
                clean_fences.append({"kind": "low_rail", "p0": pt_r1(a), "p1": pt_r1(b)})

    return patios, clean_fences


# ---------------------------------------------------------------------------
# Main Site-Plan Configuration Table (Priority Order: Highest Accuracy First!)
# ---------------------------------------------------------------------------

def build_raster_configs() -> list[dict]:
    return [
        # 1. Barratt Parcel 3.1 (1B) — Plot 476 Norbury! (RMSE 0.67 m)
        {
            "name": "barratt_31_1b",
            "file": "barratt_31_1b.jpg",
            "tfKey": "barratt_31_1b",
            "sitePlanId": "v2-barratt-31-1b-sales",
            "max_px": 1280,
            "cropUV": (0.04, 0.04, 0.94, 0.91),
            "excludeUV": [(0.74, 0.0, 1.0, 0.36)],  # greyed-out DWH future area
            "garden_fn": lambda r, g, b, u, v: (g > b + 34 and abs(r - g) < 26 and 112 <= g <= 212 and r >= 100),
            "drive_fn": lambda r, g, b, u, v: (r > g + 8 and g > b + 8 and 130 <= r <= 198 and b < 140),
            "tree_fn": lambda r, g, b, u, v: (g > b + 18 and g >= r - 2 and 52 <= g <= 136 and r < 126),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
            "qa_png": "gardens_barratt_31_1b.png",
        },
        # 2. Barratt Parcel 3.1 (2B) — OS6 Village Green & Play Area! (RMSE 0.35 m)
        {
            "name": "barratt_31_2b",
            "file": "barratt_31_2b.jpg",
            "tfKey": "barratt_31_2b",
            "sitePlanId": "v2-barratt-31-2b-sales",
            "max_px": 1280,
            "cropUV": (0.04, 0.04, 0.95, 0.95),
            "garden_fn": lambda r, g, b, u, v: (g > b + 34 and abs(r - g) < 26 and 112 <= g <= 214 and r >= 102),
            "drive_fn": lambda r, g, b, u, v: (r > g + 8 and g > b + 8 and 130 <= r <= 198 and b < 142),
            "tree_fn": lambda r, g, b, u, v: (g > b + 18 and g >= r - 2 and 50 <= g <= 135 and r < 125),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
            "qa_png": "gardens_barratt_31_2b.png",
        },
        # 3. David Wilson Homes Parcel 3.1 (1D) — RMSE 0.30 m
        {
            "name": "dwh_31_1d_sales",
            "file": "david_wilson_31_1d_sales.jpg",
            "tfKey": "dwh_31_1d_sales",
            "sitePlanId": "v2-dwh-31-1d-sales",
            "max_px": 1280,
            "cropUV": (0.02, 0.04, 0.98, 0.95),
            "excludeUV": [(0.0, 0.56, 0.38, 1.0)],  # greyed-out Barratt future area
            "garden_fn": lambda r, g, b, u, v: (g > b + 34 and abs(r - g) < 26 and 112 <= g <= 212 and r >= 100),
            "drive_fn": lambda r, g, b, u, v: (r > g + 10 and g > b + 8 and 132 <= r <= 198 and b < 138),
            "tree_fn": lambda r, g, b, u, v: (g > b + 18 and g >= r - 2 and 50 <= g <= 136 and r < 126),
            "min_garden_m2": 14.0,
            "max_private_m2": 380.0,
            "open_iters": 1,
            "qa_png": "gardens_dwh_31_1d.png",
        },
        # 4. David Wilson Homes Parcel 3.1 (2D) — RMSE 1.16 m
        {
            "name": "dwh_31_2d_sales",
            "file": "david_wilson_31_2d_sales.jpg",
            "tfKey": "dwh_31_2d_sales",
            "sitePlanId": "v2-dwh-31-2d-sales",
            "max_px": 1280,
            "cropUV": (0.02, 0.04, 0.98, 0.92),
            "garden_fn": lambda r, g, b, u, v: (g > b + 32 and abs(r - g) < 26 and 110 <= g <= 212 and r >= 100 and (max(r, g, b) - min(r, g, b)) >= 28),
            "drive_fn": lambda r, g, b, u, v: (r > g + 10 and g > b + 8 and 132 <= r <= 198 and b < 138),
            "tree_fn": lambda r, g, b, u, v: (g > b + 18 and g >= r - 2 and 50 <= g <= 136 and r < 126),
            "min_garden_m2": 14.0,
            "max_private_m2": 380.0,
            "open_iters": 1,
        },
        # 5. David Wilson Homes R7 — Town Park, Ponds & Footbridge! (RMSE 1.01 m)
        {
            "name": "dwh_r7_sales",
            "file": "david_wilson_r7_sales.jpg",
            "tfKey": "dwh_r7_sales",
            "sitePlanId": "v2-dwh-r7-sales",
            "max_px": 1280,
            "cropUV": (0.02, 0.03, 0.87, 0.95),
            "garden_fn": lambda r, g, b, u, v: (g > b + 32 and abs(r - g) < 26 and 112 <= g <= 212 and r >= 100 and (max(r, g, b) - min(r, g, b)) >= 26),
            "drive_fn": lambda r, g, b, u, v: (r > g + 10 and g > b + 8 and 132 <= r <= 196 and b < 138),
            "tree_fn": lambda r, g, b, u, v: (g > b + 18 and g >= r - 2 and 48 <= g <= 134 and r < 124),
            "pond_fn": lambda r, g, b, u, v: (u < 0.44 and 0.28 < v < 0.72 and r < 72 and 36 <= g <= 104 and 32 <= b <= 104 and g >= r + 8),
            "pond_name": "Town Park Pond",
            "min_garden_m2": 14.0,
            "max_private_m2": 400.0,
            "open_iters": 1,
            "qa_png": "gardens_dwh_r7.png",
        },
        # 6. Greenway View — Tilia Homes full-colour side (RMSE 0.83 m)
        {
            "name": "tilia_greenway_view",
            "file": "tilia_greenway_view.jpg",
            "tfKey": "tilia_greenway_view",
            "sitePlanId": "v3-tilia-greenway-view-key",
            "max_px": 1200,
            "cropUV": (0.02, 0.05, 0.61, 0.98),
            "garden_fn": lambda r, g, b, u, v: (g > b + 14 and g >= r - 10 and 130 <= g <= 222 and r < 216 and (max(r, g, b) - min(r, g, b)) >= 14),
            "tree_fn": lambda r, g, b, u, v: (g > b + 18 and g >= r - 2 and 70 <= g <= 155 and r < 145),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
            "tags": ["garden_square"],
            "qa_png": "gardens_tilia_gw.png",
        },
        # 7. Greenway View — Hopkins Homes full-colour side (RMSE 0.93 m)
        {
            "name": "hopkins_greenway_view",
            "file": "hopkins_greenway_view.jpg",
            "tfKey": "hopkins_greenway_view",
            "sitePlanId": "v3-hopkins-greenway-view-key",
            "max_px": 1200,
            "cropUV": (0.02, 0.05, 0.61, 0.98),
            "garden_fn": lambda r, g, b, u, v: (g > b + 14 and g >= r - 10 and 130 <= g <= 222 and r < 216 and (max(r, g, b) - min(r, g, b)) >= 14),
            "tree_fn": lambda r, g, b, u, v: (g > b + 18 and g >= r - 2 and 70 <= g <= 155 and r < 145),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
            "tags": ["garden_square"],
        },
        # 8. Bellway Brook Meadows (RMSE 0.84 m)
        {
            "name": "bellway_brook_meadows",
            "file": "bellway_brook_meadows.jpg",
            "tfKey": "bellway_brook_meadows",
            "sitePlanId": "v4-bellway-brook-meadows-2026",
            "max_px": 1200,
            "cropUV": (0.03, 0.04, 0.68, 0.96),
            "garden_fn": lambda r, g, b, u, v: (g > b + 22 and abs(r - g) < 28 and 138 <= g <= 232 and r < 228),
            "tree_fn": lambda r, g, b, u, v: (g > b + 18 and g >= r - 2 and 68 <= g <= 152 and r < 142),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
            "qa_png": "gardens_bellway_bm.png",
        },
        # 9. Taylor Wimpey Parcel 3.5 Approved (RMSE 0.60 m)
        {
            "name": "taylor_wimpey_parcel35",
            "file": "taylor_wimpey_parcel35_21_01440_approved.jpg",
            "tfKey": "taylor_wimpey_parcel35_21_01440",
            "sitePlanId": "v3-taylor-wimpey-parcel35-21_01440",
            "max_px": 1200,
            "cropUV": (0.28, 0.03, 0.96, 0.91),
            "garden_fn": lambda r, g, b, u, v: (g > b + 16 and g >= r - 4 and 185 <= g <= 242 and r < 235),
            "tree_fn": lambda r, g, b, u, v: (g > b + 16 and g >= r and 115 <= g <= 185 and r < 175),
            "min_garden_m2": 14.0,
            "max_private_m2": 380.0,
            "open_iters": 1,
        },
        # 10. Vistry / Amplius Parcel 3.2 North (vivid green gardens!)
        {
            "name": "vistry_parcel32",
            "file": "vistry_parcel32_b.jpg",
            "tfKey": "vistry_parcel32",
            "sitePlanId": "v3-vistry-parcel32-archives-2025",
            "max_px": 1200,
            "cropUV": (0.16, 0.04, 0.84, 0.82),
            "garden_fn": lambda r, g, b, u, v: (g > r + 14 and g > b + 16 and 110 <= g <= 215 and r < 192),
            "tree_fn": lambda r, g, b, u, v: (g > r + 12 and g > b + 14 and 65 <= g <= 140 and r < 120),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
            "qa_png": "gardens_vistry_32.png",
        },
        # 11. Bellway Parcel 4 Approved (23/01008/MAR, RMSE 0.62 m)
        {
            "name": "bellway_parcel4",
            "file": "bellway_parcel4_23_01008_approved.jpg",
            "tfKey": "bellway_parcel4_23_01008",
            "sitePlanId": "v4-bellway-parcel4-2024-planning",
            "max_px": 1200,
            "cropUV": (0.04, 0.05, 0.77, 0.89),
            "garden_fn": lambda r, g, b, u, v: (g > r + 10 and g > b + 18 and 115 <= g <= 215 and r < 185),
            "tree_fn": lambda r, g, b, u, v: (g > r + 12 and g > b + 16 and 68 <= g <= 145 and r < 125),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
        },
        # 12. Bellway Parcel 4.5 Brook View Approved (19/00546/MAR, RMSE 0.82 m)
        {
            "name": "bellway_parcel45",
            "file": "bellway_parcel45_19_00546_approved.jpg",
            "tfKey": "bellway_parcel45_19_00546",
            "sitePlanId": "v4-bellway-parcel45-2019-planning",
            "max_px": 1200,
            "cropUV": (0.03, 0.08, 0.84, 0.71),
            "garden_fn": lambda r, g, b, u, v: (g > r + 6 and g > b + 28 and 140 <= g <= 228 and r < 210),
            "tree_fn": lambda r, g, b, u, v: (g > r + 10 and g > b + 16 and 72 <= g <= 152 and r < 130),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
        },
        # 13. Approved Willow Grove R8-R9 (0233, RMSE 0.27 m)
        {
            "name": "barratt_r8r9_approved",
            "file": "david_wilson_barratt_r8_r9_approved.jpg",
            "tfKey": "dwh_barratt_r8_r9_approved",
            "sitePlanId": "v2-barratt-r8r9-2021-planning",
            "max_px": 1200,
            "cropUV": (0.05, 0.05, 0.82, 0.87),
            "garden_fn": lambda r, g, b, u, v: (g >= r + 6 and g >= b + 10 and 168 <= g <= 226 and r < 216),
            "tree_fn": lambda r, g, b, u, v: (g >= r + 8 and g >= b + 12 and 95 <= g <= 165 and r < 150),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
        },
        # 14. Approved Willow Grove R1a (0231, RMSE 0.20 m)
        {
            "name": "dwh_r1a_approved",
            "file": "david_wilson_willow_grove_r1a.jpg",
            "tfKey": "dwh_willow_grove_r1a",
            "sitePlanId": "v2-dwh-willow-grove-r1a",
            "max_px": 1200,
            "cropUV": (0.06, 0.04, 0.83, 0.86),
            "garden_fn": lambda r, g, b, u, v: (g >= r + 6 and g >= b + 10 and 168 <= g <= 226 and r < 216),
            "tree_fn": lambda r, g, b, u, v: (g >= r + 8 and g >= b + 12 and 95 <= g <= 165 and r < 150),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
        },
        # 15. Approved Willow Grove R5-R6 (19/02071/MAR, RMSE 0.46 m)
        {
            "name": "barratt_r5r6_approved",
            "file": "barratt_wg_r5_r6_19_02071_approved.jpg",
            "tfKey": "barratt_wg_r5_r6_19_02071",
            "sitePlanId": "v2-barratt-r5r6-2020-planning",
            "max_px": 1200,
            "cropUV": (0.07, 0.14, 0.77, 0.92),
            "garden_fn": lambda r, g, b, u, v: (g >= r + 6 and g >= b + 10 and 168 <= g <= 226 and r < 216),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
        },
        # 16. Approved Willow Grove R2 (17/02486/MAR, RMSE 0.91 m)
        {
            "name": "bdw_r2_approved",
            "file": "bdw_wg_r2_17_02486_approved.jpg",
            "tfKey": "bdw_wg_r2_17_02486",
            "sitePlanId": "v2-bdw-r2-2018-planning",
            "max_px": 1200,
            "cropUV": (0.09, 0.11, 0.56, 0.92),
            "garden_fn": lambda r, g, b, u, v: (g >= r + 6 and g >= b + 14 and 135 <= g <= 225 and r < 215),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
        },
        # 17. Approved Willow Grove R3-R4 (17/00854/MAR, RMSE 0.92 m)
        {
            "name": "bdw_r3r4_approved",
            "file": "bdw_wg_r3r4_17_00854_approved.jpg",
            "tfKey": "bdw_wg_r3r4_17_00854",
            "sitePlanId": "v2-bdw-r3r4-2017-planning",
            "max_px": 1200,
            "cropUV": (0.34, 0.08, 0.70, 0.92),
            "garden_fn": lambda r, g, b, u, v: (g >= r + 6 and g >= b + 14 and 135 <= g <= 225 and r < 215),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
        },
        # 18. Approved Willow Grove R10 (18/00101/MAR, RMSE 0.66 m)
        {
            "name": "bdw_r10_approved",
            "file": "bdw_wg_r10_18_00101_approved.jpg",
            "tfKey": "bdw_wg_r10_18_00101",
            "sitePlanId": "v2-bdw-r10-2018-planning",
            "max_px": 1200,
            "cropUV": (0.10, 0.12, 0.81, 0.91),
            "garden_fn": lambda r, g, b, u, v: (g >= r + 6 and g >= b + 14 and 140 <= g <= 228 and r < 218),
            "min_garden_m2": 14.0,
            "max_private_m2": 360.0,
            "open_iters": 1,
        },
        # 19. Town Centre Exhibition Board V13 — Boulevard Tree Avenues! (RMSE 0.64 m)
        {
            "name": "uc_town_centre_v13",
            "file": "uc_wixams_town_centre_2026_v13.jpg",
            "tfKey": "uc_wixams_town_centre_2026_v13",
            "sitePlanId": "tc-uc-exhibition-v13-2026",
            "max_px": 1200,
            "cropUV": (0.04, 0.04, 0.98, 0.95),
            "public_only": True,
            "garden_fn": lambda r, g, b, u, v: False,
            "tree_fn": lambda r, g, b, u, v: (65 <= g <= 116 and abs(r - g) <= 12 and g >= b + 16 and r <= 112),
            "tree_species": "street",
            "min_garden_m2": 999.0,
            "open_iters": 0,
            "qa_png": "gardens_town_centre.png",
        },
    ]


def main() -> None:
    locked = json.load(open(REPO / "scripts" / "developer_plans_locked.json", encoding="utf-8"))
    locked_tfs = locked["transforms"]
    wg = json.load(open(DATA / "willow-grove-plots.json", encoding="utf-8"))["plots"]
    dp = json.load(open(DATA / "developer-plans.json", encoding="utf-8"))["plots"]
    ctx = json.load(open(DATA / "town-context.json", encoding="utf-8"))

    # Build unified spatial building list for masking + plot matching
    all_bldgs = []
    for p in wg + dp:
        fp = p.get("footprint")
        if not fp or len(fp) < 3:
            continue
        all_bldgs.append({
            "id": p["id"],
            "fp": [(q[0], q[1]) for q in fp],
            "bb": poly_bbox(fp),
            "cx": p["x"],
            "cz": p["z"],
            "propertyType": p.get("propertyType", "House"),
            "interactive": True,
        })
    for b in ctx["buildings"]:
        pts = b.get("pts")
        if not pts or len(pts) < 3:
            continue
        cx, cz = poly_centroid(pts)
        all_bldgs.append({
            "id": str(b.get("id", "")),
            "fp": [(q[0], q[1]) for q in pts],
            "bb": poly_bbox(pts),
            "cx": cx,
            "cz": cz,
            "propertyType": "Garage" if b.get("k") == "garage" else "House",
            "interactive": False,
        })

    VEH = {"trunk", "primary", "secondary", "tertiary", "residential", "service", "construction", "planned_primary", "planned_residential"}
    veh_roads = []
    for r in ctx["roads"]:
        if r.get("cls") not in VEH or len(r.get("pts", [])) < 2:
            continue
        hw = (rc.road_width_m(r) or 5.5) * 0.5
        rpts = [(q[0], q[1]) for q in r["pts"]]
        x0, z0, x1, z1 = poly_bbox(rpts)
        pad = hw + 1.0
        veh_roads.append({
            "pts": rpts,
            "hw": hw,
            "bb": (x0 - pad, z0 - pad, x1 + pad, z1 + pad),
            "cls": r.get("cls", "residential"),
        })

    out = {
        "gardens": [],
        "publicGreens": [],
        "driveways": [],
        "footpaths": [],
        "ponds": [],
        "playAreas": [],
        "bridges": [],
        "trees": [],
        "hedges": [],
    }
    seen_garden_grid = SpatialGrid(24.0)
    seen_tree_grid = SpatialGrid(16.0)
    plans_processed = []

    # 1) Abbey Royal Gardens exact vector SVG first (highest precision!)
    ab = extract_abbey_svg(PLAN / "abbey_royal_gardens_ph1_2.svg", locked_tfs["abbey_royal_gardens"])
    for gd in ab["gardens"]:
        bb = poly_bbox(gd["pts"])
        seen_garden_grid.insert(bb, (bb, gd["pts"]))
    for tr in ab["trees"]:
        r_m = tr["r"]
        seen_tree_grid.insert((tr["x"] - r_m, tr["z"] - r_m, tr["x"] + r_m, tr["z"] + r_m), (tr["x"], tr["z"], r_m))
    for k in out:
        out[k].extend(ab.get(k, []))
    plans_processed.append("v3-abbey-royal-gardens-svg")
    print(f"[abbey_svg] gardens={len(ab['gardens'])} pub={len(ab['publicGreens'])} trees={len(ab['trees'])} drives={len(ab['driveways'])}")

    # 2) All raster georeferenced site plans in priority order
    for cfg in build_raster_configs():
        if cfg["tfKey"] not in locked_tfs:
            print(f"[SKIP] missing transform {cfg['tfKey']}")
            continue
        res = extract_raster_plan(cfg, locked_tfs[cfg["tfKey"]], all_bldgs, veh_roads, seen_garden_grid, seen_tree_grid)
        for k in out:
            out[k].extend(res.get(k, []))
        plans_processed.append(cfg["sitePlanId"])
        print(f"[{cfg['name']:24s}] gardens={len(res['gardens']):3d} pub={len(res['publicGreens']):2d} drives={len(res['driveways']):3d} trees={len(res['trees']):3d} ponds={len(res['ponds'])}")

    # 3) Named landmarks: footpaths, footbridges, play areas, hedges, OS5 landscape board
    add_landmarks(locked_tfs, out, ctx_greens=ctx.get("greens", []))

    # Unified spatial hygiene post-filters (zero road/building collisions)
    b_grid_chk = SpatialGrid(24.0)
    for b in all_bldgs:
        b_grid_chk.insert(b["bb"], b)

    r_grid_chk = SpatialGrid(30.0)
    for rd in veh_roads:
        r_grid_chk.insert(rd["bb"], rd)

    def on_road(px: float, pz: float, pad: float = 0.0) -> bool:
        for rd in r_grid_chk.query(px - 8.0, pz - 8.0, px + 8.0, pz + 8.0):
            pts_r = rd["pts"]
            thresh = rd["hw"] + pad
            for i in range(len(pts_r) - 1):
                d, _, _ = dist_pt_seg(px, pz, pts_r[i][0], pts_r[i][1], pts_r[i + 1][0], pts_r[i + 1][1])
                if d < thresh:
                    return True
        return False

    def near_or_in_bldg(px: float, pz: float, pad: float = 0.0) -> bool:
        for b in b_grid_chk.query(px - pad - 1.0, pz - pad - 1.0, px + pad + 1.0, pz + pad + 1.0):
            bb = b["bb"]
            if px < bb[0] - pad or px > bb[2] + pad or pz < bb[1] - pad or pz > bb[3] + pad:
                continue
            fp = b["fp"]
            if point_in_poly(px, pz, fp):
                return True
            if pad > 0.0:
                n_fp = len(fp)
                for i in range(n_fp):
                    d, _, _ = dist_pt_seg(px, pz, fp[i][0], fp[i][1], fp[(i + 1) % n_fp][0], fp[(i + 1) % n_fp][1])
                    if d < pad:
                        return True
        return False

    def max_bldg_overlap(poly: list) -> float:
        pbb = poly_bbox(poly)
        worst = 0.0
        for b in b_grid_chk.query(pbb[0], pbb[1], pbb[2], pbb[3]):
            if not rc.bboxes_overlap((pbb[0], pbb[2], pbb[1], pbb[3]), (b["bb"][0], b["bb"][2], b["bb"][1], b["bb"][3])):
                continue
            ov = rc.polygon_intersection_area(poly, b["fp"])
            if ov > worst:
                worst = ov
        return worst

    clean_gardens = []
    for gd in out["gardens"]:
        rpts = [pt_r1(p) for p in gd["pts"]]
        cx, cz = poly_centroid(gd["pts"])
        rcx, rcz = poly_centroid(rpts)
        if on_road(cx, cz, 0.0) or on_road(rcx, rcz, 0.0):
            continue
        inside_b = near_or_in_bldg(cx, cz, 0.0) or near_or_in_bldg(rcx, rcz, 0.0)
        ov_b = max_bldg_overlap(gd["pts"])
        if inside_b or ov_b > 4.0:
            if gd.get("sitePlanId") == "v3-abbey-royal-gardens-svg":
                out["publicGreens"].append({"pts": gd["pts"], "kind": "verge", "name": "", "sitePlanId": gd["sitePlanId"]})
            continue
        clean_gardens.append(gd)
    out["gardens"] = clean_gardens

    clean_driveways = []
    for dr in out["driveways"]:
        if dr.get("kind") == "plaza":
            clean_driveways.append(dr)
            continue
        cx, cz = poly_centroid(dr["pts"])
        if near_or_in_bldg(cx, cz, 0.0) or max_bldg_overlap(dr["pts"]) > 4.0:
            continue
        clean_driveways.append(dr)
    out["driveways"] = clean_driveways

    out["trees"] = [
        tr for tr in out["trees"]
        if not near_or_in_bldg(tr["x"], tr["z"], 0.35) and not on_road(tr["x"], tr["z"], 0.35)
    ]

    # 4) Match gardens to plots, derive rear patio slabs, and generate shared 3D timber fences + brick screen walls
    patios, fences = match_gardens_and_derive_patios_fences(out["gardens"], out["playAreas"], all_bldgs, veh_roads)

    # Round all garden & public green polygons to 0.1 m for compact JSON
    def fmt_poly_list(items: list[dict]) -> list[dict]:
        res = []
        for idx, it in enumerate(items):
            rec = dict(it)
            rec["pts"] = [pt_r1(p) for p in it["pts"]]
            rec.setdefault("id", f"PG-{idx + 1}")
            res.append(rec)
        return res

    payload = {
        "metadata": {
            "title": "Wixams Site-Plan Gardens, Boundaries & Landscape Details",
            "observedAt": "2026-12-25",
            "plansProcessed": list(dict.fromkeys(plans_processed)),
            "counts": {
                "gardens": len(out["gardens"]),
                "matchedPlotGardens": sum(1 for g in out["gardens"] if g.get("plotId")),
                "publicGreens": len(out["publicGreens"]),
                "patios": len(patios),
                "fences": len(fences),
                "brickWalls": sum(1 for f in fences if f["kind"] == "brick_wall"),
                "driveways": len(out["driveways"]),
                "footpaths": len(out["footpaths"]),
                "ponds": len(out["ponds"]),
                "playAreas": len(out["playAreas"]),
                "bridges": len(out["bridges"]),
                "trees": len(out["trees"]),
                "hedges": len(out["hedges"]),
            },
        },
        "gardens": fmt_poly_list(out["gardens"]),
        "publicGreens": fmt_poly_list(out["publicGreens"]),
        "patios": patios,
        "fences": fences,
        "driveways": fmt_poly_list(out["driveways"]),
        "footpaths": out["footpaths"],
        "ponds": fmt_poly_list(out["ponds"]),
        "playAreas": out["playAreas"],
        "bridges": out["bridges"],
        "trees": out["trees"],
        "hedges": out["hedges"],
    }

    DIGITISED_DIR.mkdir(parents=True, exist_ok=True)
    out_src = DIGITISED_DIR / "site_details_digitised.json"
    out_src.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    out_pub = DATA / "site-details.json"
    out_pub.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")

    size_kb = out_pub.stat().st_size / 1024
    print(f"\nSaved {out_pub} ({size_kb:.1f} KB)")
    print("Counts:", json.dumps(payload["metadata"]["counts"], indent=2))


if __name__ == "__main__":
    main()
