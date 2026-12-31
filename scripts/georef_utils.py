#!/usr/bin/env python3
"""
Pure-Python georeferencing, raster inspection, and alignment cross-check toolkit
for Wixams 3D (uses macOS `sips` for image conversion — zero pip dependencies).

Features:
  - 2D similarity transform fitting with STRICT held-out independent check points
    (never reports 0 m RMSE when degrees of freedom are zero).
  - Uncompressed 24-bit BMP reader/writer for pixel inspection, coordinate grids,
    colour segmentation, and visual alignment cross-checks.
  - Polygon overlap checker (SAT / edge intersection / point-in-polygon) for
    OSM vs. developer building deduplication.
"""

from __future__ import annotations

import json
import math
import struct
import subprocess
import tempfile
from pathlib import Path
from typing import Iterable


# ---------------------------------------------------------------------------
# 2D Similarity Transform & Validation
# ---------------------------------------------------------------------------

def fit_similarity(
    src_pts: list[tuple[float, float]],
    dst_pts: list[tuple[float, float]],
) -> dict:
    """Fit 2D similarity (x', z') = (a*u - b*v + tx, b*u + a*v + ty)."""
    n = len(src_pts)
    if n < 2 or n != len(dst_pts):
        raise ValueError("Need >= 2 matching point pairs for 2D similarity fit")
    msx = sum(p[0] for p in src_pts) / n
    msy = sum(p[1] for p in src_pts) / n
    mdx = sum(p[0] for p in dst_pts) / n
    mdy = sum(p[1] for p in dst_pts) / n
    a_num = b_num = den = 0.0
    for (sx, sy), (dx, dy) in zip(src_pts, dst_pts):
        xs, ys = sx - msx, sy - msy
        xd, yd = dx - mdx, dy - mdy
        a_num += xs * xd + ys * yd
        b_num += xs * yd - ys * xd
        den += xs * xs + ys * ys
    if den < 1e-12:
        raise ValueError("Degenerate source points (zero spread)")
    a = a_num / den
    b = b_num / den
    tx = mdx - (a * msx - b * msy)
    ty = mdy - (b * msx + a * msy)
    errs = [
        math.hypot((a * sx - b * sy + tx) - dx, (b * sx + a * sy + ty) - dy)
        for (sx, sy), (dx, dy) in zip(src_pts, dst_pts)
    ]
    dof = 2 * n - 4
    rmse = math.sqrt(sum(e * e for e in errs) / n) if dof > 0 else None
    return {
        "a": round(a, 7),
        "b": round(b, 7),
        "tx": round(tx, 3),
        "ty": round(ty, 3),
        "scale": round(math.hypot(a, b), 6),
        "rotationDeg": round(math.degrees(math.atan2(b, a)), 3),
        "rmseM": round(rmse, 2) if rmse is not None else None,
        "maxFitResidualM": round(max(errs), 2) if dof > 0 else None,
        "fitResidualsM": [round(e, 2) for e in errs],
        "gcpCount": n,
        "dof": dof,
    }


def fit_similarity_with_validation(
    fit_gcps: list[tuple[tuple[float, float], tuple[float, float], str]],
    check_gcps: list[tuple[tuple[float, float], tuple[float, float], str]],
) -> dict:
    """
    Fit strictly on fit_gcps and evaluate honestly on held-out check_gcps.
    Each GCP is ((u, v), (x, z), label).
    """
    src = [g[0] for g in fit_gcps]
    dst = [g[1] for g in fit_gcps]
    tf = fit_similarity(src, dst)
    tf["fitLabels"] = [g[2] for g in fit_gcps]

    if check_gcps:
        c_errs = []
        c_details = []
        for (u, v), (x, z), label in check_gcps:
            px, pz = apply_tf(tf, u, v)
            e = math.hypot(px - x, pz - z)
            c_errs.append(e)
            c_details.append({"label": label, "errM": round(e, 2), "pred": [round(px, 1), round(pz, 1)], "obs": [round(x, 1), round(z, 1)]})
        tf["checkCount"] = len(check_gcps)
        tf["independentCheckRmseM"] = round(math.sqrt(sum(e * e for e in c_errs) / len(c_errs)), 2)
        tf["maxCheckResidualM"] = round(max(c_errs), 2)
        tf["checkDetails"] = c_details
    else:
        tf["checkCount"] = 0
        tf["independentCheckRmseM"] = None
        tf["maxCheckResidualM"] = None
        tf["checkDetails"] = []
    return tf


def apply_tf(tf: dict, u: float, v: float) -> tuple[float, float]:
    return (tf["a"] * u - tf["b"] * v + tf["tx"], tf["b"] * u + tf["a"] * v + tf["ty"])


def inv_tf(tf: dict, x: float, z: float) -> tuple[float, float]:
    a, b, tx, ty = tf["a"], tf["b"], tf["tx"], tf["ty"]
    det = a * a + b * b
    dx, dz = x - tx, z - ty
    return ((a * dx + b * dz) / det, (-b * dx + a * dz) / det)


def corners_from_transform(tf: dict, width: int, height: int) -> list[list[float]]:
    """Return [TL, TR, BR, BL] world (x, z) coordinates."""
    return [
        [round(v, 2) for v in apply_tf(tf, 0, 0)],
        [round(v, 2) for v in apply_tf(tf, width, 0)],
        [round(v, 2) for v in apply_tf(tf, width, height)],
        [round(v, 2) for v in apply_tf(tf, 0, height)],
    ]


def scale_transform_for_image(tf: dict, src_w: int, src_h: int, dst_w: int, dst_h: int) -> dict:
    """Adjust a pixel transform fitted on (src_w, src_h) to apply to (dst_w, dst_h)."""
    sx = src_w / dst_w
    sy = src_h / dst_h
    if abs(sx - sy) > 0.01:
        # Use average scale (sips preserves aspect ratio)
        s = (sx + sy) * 0.5
    else:
        s = sx
    out = dict(tf)
    out["a"] = round(tf["a"] * s, 7)
    out["b"] = round(tf["b"] * s, 7)
    out["scale"] = round(math.hypot(out["a"], out["b"]), 6)
    return out


# ---------------------------------------------------------------------------
# Pure-Python 24/32-bit BMP Canvas (via macOS sips)
# ---------------------------------------------------------------------------

class Bitmap:
    """Lightweight top-down RGB bytearray canvas backed by macOS sips I/O."""

    def __init__(self, width: int, height: int, bg: tuple[int, int, int] = (248, 249, 247)):
        self.width = width
        self.height = height
        self.data = bytearray(bytes(bg) * (width * height))

    @classmethod
    def from_image(cls, path: Path | str, max_px: int | None = None) -> "Bitmap":
        p = Path(path)
        with tempfile.TemporaryDirectory() as td:
            bmp_path = Path(td) / "work.bmp"
            cmd = ["sips", "-s", "format", "bmp"]
            if max_px:
                cmd += ["-Z", str(max_px)]
            cmd += [str(p), "--out", str(bmp_path)]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            return cls._read_bmp(bmp_path)

    @classmethod
    def _read_bmp(cls, bmp_path: Path) -> "Bitmap":
        raw = bmp_path.read_bytes()
        if raw[:2] != b"BM":
            raise ValueError(f"Not a BMP file: {bmp_path}")
        pixel_offset = struct.unpack_from("<I", raw, 10)[0]
        width, height = struct.unpack_from("<ii", raw, 18)
        bpp = struct.unpack_from("<H", raw, 28)[0]
        comp = struct.unpack_from("<I", raw, 30)[0]
        top_down = height < 0
        height = abs(height)
        if bpp not in (24, 32) or comp not in (0, 3):
            raise ValueError(f"Unsupported BMP format: bpp={bpp}, compression={comp}")
        bytes_px = bpp // 8
        row_stride = ((width * bytes_px + 3) // 4) * 4
        bm = cls.__new__(cls)
        bm.width = width
        bm.height = height
        out = bytearray(width * height * 3)
        for y in range(height):
            src_y = y if top_down else (height - 1 - y)
            src_off = pixel_offset + src_y * row_stride
            dst_off = y * width * 3
            if bytes_px == 3:
                row = raw[src_off : src_off + width * 3]
                # BGR -> RGB
                out[dst_off : dst_off + width * 3 : 3] = row[2::3]
                out[dst_off + 1 : dst_off + width * 3 : 3] = row[1::3]
                out[dst_off + 2 : dst_off + width * 3 : 3] = row[0::3]
            else:
                row = raw[src_off : src_off + width * 4]
                out[dst_off : dst_off + width * 3 : 3] = row[2::4]
                out[dst_off + 1 : dst_off + width * 3 : 3] = row[1::4]
                out[dst_off + 2 : dst_off + width * 3 : 3] = row[0::4]
        bm.data = out
        return bm

    def save(self, path: Path | str, fmt: str = "png", quality: int | None = None) -> None:
        out_path = Path(path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        w, h = self.width, self.height
        row_stride = ((w * 3 + 3) // 4) * 4
        pad = b"\x00" * (row_stride - w * 3)
        img_bytes = row_stride * h
        header = struct.pack(
            "<2sIHHI", b"BM", 54 + img_bytes, 0, 0, 54
        ) + struct.pack(
            "<IiiHHIIiiII", 40, w, -h, 1, 24, 0, img_bytes, 2835, 2835, 0, 0
        )
        with tempfile.TemporaryDirectory() as td:
            bmp_path = Path(td) / "out.bmp"
            with open(bmp_path, "wb") as f:
                f.write(header)
                for y in range(h):
                    off = y * w * 3
                    row = self.data[off : off + w * 3]
                    bgr = bytearray(w * 3)
                    bgr[0::3] = row[2::3]
                    bgr[1::3] = row[1::3]
                    bgr[2::3] = row[0::3]
                    f.write(bgr)
                    if pad:
                        f.write(pad)
            if fmt == "bmp":
                out_path.write_bytes(bmp_path.read_bytes())
                return
            cmd = ["sips", "-s", "format", fmt]
            if quality is not None:
                cmd += ["-s", "formatOptions", str(quality)]
            cmd += [str(bmp_path), "--out", str(out_path)]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    def get(self, x: int, y: int) -> tuple[int, int, int]:
        off = (y * self.width + x) * 3
        return (self.data[off], self.data[off + 1], self.data[off + 2])

    def set(self, x: int, y: int, rgb: tuple[int, int, int], alpha: float = 1.0) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            off = (y * self.width + x) * 3
            if alpha >= 0.999:
                self.data[off] = rgb[0]
                self.data[off + 1] = rgb[1]
                self.data[off + 2] = rgb[2]
            else:
                ia = 1.0 - alpha
                self.data[off] = int(self.data[off] * ia + rgb[0] * alpha)
                self.data[off + 1] = int(self.data[off + 1] * ia + rgb[1] * alpha)
                self.data[off + 2] = int(self.data[off + 2] * ia + rgb[2] * alpha)

    def line(
        self, x0: float, y0: float, x1: float, y1: float,
        rgb: tuple[int, int, int], thickness: int = 1, alpha: float = 1.0,
    ) -> None:
        dx = x1 - x0
        dy = y1 - y0
        steps = max(1, int(max(abs(dx), abs(dy))))
        r = max(0, thickness // 2)
        for i in range(steps + 1):
            t = i / steps
            px = int(round(x0 + dx * t))
            py = int(round(y0 + dy * t))
            if r == 0:
                self.set(px, py, rgb, alpha)
            else:
                for oy in range(-r, r + 1):
                    for ox in range(-r, r + 1):
                        self.set(px + ox, py + oy, rgb, alpha)

    def polyline(self, pts: Iterable[tuple[float, float]], rgb: tuple[int, int, int], thickness: int = 1, alpha: float = 1.0, closed: bool = False) -> None:
        pl = list(pts)
        for i in range(len(pl) - 1):
            self.line(pl[i][0], pl[i][1], pl[i + 1][0], pl[i + 1][1], rgb, thickness, alpha)
        if closed and len(pl) >= 3:
            self.line(pl[-1][0], pl[-1][1], pl[0][0], pl[0][1], rgb, thickness, alpha)

    def circle(self, cx: float, cy: float, radius: int, rgb: tuple[int, int, int], fill: bool = True, alpha: float = 1.0) -> None:
        icx, icy = int(round(cx)), int(round(cy))
        r2 = radius * radius
        for oy in range(-radius, radius + 1):
            for ox in range(-radius, radius + 1):
                d2 = ox * ox + oy * oy
                if fill:
                    if d2 <= r2:
                        self.set(icx + ox, icy + oy, rgb, alpha)
                else:
                    if abs(d2 - r2) <= radius:
                        self.set(icx + ox, icy + oy, rgb, alpha)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int], alpha: float = 1.0) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.width, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.height, max(y0, y1))
        for y in range(ya, yb):
            for x in range(xa, xb):
                self.set(x, y, rgb, alpha)

    def draw_text(self, x: int, y: int, text: str, rgb: tuple[int, int, int] = (20, 20, 20), scale: int = 2, bg: tuple[int, int, int] | None = None) -> None:
        if bg is not None:
            tw = len(text) * 6 * scale + 2 * scale
            th = 7 * scale + 2 * scale
            self.fill_rect(x - scale, y - scale, x + tw, y + th, bg, alpha=0.82)
        cx = x
        for ch in text.upper():
            glyph = _FONT_3X5.get(ch, _FONT_3X5[" "])
            for ry, row in enumerate(glyph):
                for rx, c in enumerate(row):
                    if c == "#":
                        for sy in range(scale):
                            for sx in range(scale):
                                self.set(cx + rx * scale + sx, y + ry * scale + sy, rgb)
            cx += 4 * scale


# Compact 3x5 bitmap font for legible labels without Pillow
_FONT_3X5: dict[str, list[str]] = {
    "0": ["###", "# #", "# #", "# #", "###"],
    "1": [" # ", "## ", " # ", " # ", "###"],
    "2": ["###", "  #", "###", "#  ", "###"],
    "3": ["###", "  #", " ##", "  #", "###"],
    "4": ["# #", "# #", "###", "  #", "  #"],
    "5": ["###", "#  ", "###", "  #", "###"],
    "6": ["###", "#  ", "###", "# #", "###"],
    "7": ["###", "  #", " # ", " # ", " # "],
    "8": ["###", "# #", "###", "# #", "###"],
    "9": ["###", "# #", "###", "  #", "###"],
    "-": ["   ", "   ", "###", "   ", "   "],
    ".": ["   ", "   ", "   ", "   ", " # "],
    ",": ["   ", "   ", "   ", " # ", "#  "],
    ":": ["   ", " # ", "   ", " # ", "   "],
    "+": ["   ", " # ", "###", " # ", "   "],
    "/": ["  #", "  #", " # ", "#  ", "#  "],
    " ": ["   ", "   ", "   ", "   ", "   "],
    "A": [" # ", "# #", "###", "# #", "# #"],
    "B": ["## ", "# #", "## ", "# #", "## "],
    "C": ["###", "#  ", "#  ", "#  ", "###"],
    "D": ["## ", "# #", "# #", "# #", "## "],
    "E": ["###", "#  ", "## ", "#  ", "###"],
    "F": ["###", "#  ", "## ", "#  ", "#  "],
    "G": ["###", "#  ", "# #", "# #", "###"],
    "H": ["# #", "# #", "###", "# #", "# #"],
    "I": ["###", " # ", " # ", " # ", "###"],
    "J": ["  #", "  #", "  #", "# #", "###"],
    "K": ["# #", "# #", "## ", "# #", "# #"],
    "L": ["#  ", "#  ", "#  ", "#  ", "###"],
    "M": ["# #", "###", "###", "# #", "# #"],
    "N": ["###", "# #", "# #", "# #", "# #"],
    "O": ["###", "# #", "# #", "# #", "###"],
    "P": ["###", "# #", "###", "#  ", "#  "],
    "Q": ["###", "# #", "# #", " ##", "  #"],
    "R": ["## ", "# #", "## ", "# #", "# #"],
    "S": ["###", "#  ", "###", "  #", "###"],
    "T": ["###", " # ", " # ", " # ", " # "],
    "U": ["# #", "# #", "# #", "# #", "###"],
    "V": ["# #", "# #", "# #", " # ", " # "],
    "W": ["# #", "# #", "###", "###", "# #"],
    "X": ["# #", "# #", " # ", "# #", "# #"],
    "Y": ["# #", "# #", " # ", " # ", " # "],
    "Z": ["###", "  #", " # ", "#  ", "###"],
}


def render_grid_image(src_img: Path | str, out_png: Path | str, step: int = 100, max_px: int | None = None) -> tuple[int, int]:
    """Render a site plan image with a labeled pixel coordinate grid."""
    bm = Bitmap.from_image(src_img, max_px=max_px)
    w, h = bm.width, bm.height
    minor = step // 2
    if minor >= 25:
        for x in range(0, w, minor):
            if x % step != 0:
                bm.line(x, 0, x, h - 1, (180, 180, 220), 1, 0.30)
        for y in range(0, h, minor):
            if y % step != 0:
                bm.line(0, y, w - 1, y, (180, 180, 220), 1, 0.30)
    for x in range(0, w, step):
        bm.line(x, 0, x, h - 1, (220, 40, 40), 1, 0.52)
        bm.draw_text(x + 3, 6, str(x), (180, 0, 0), scale=2, bg=(255, 255, 255))
        bm.draw_text(x + 3, h - 18, str(x), (180, 0, 0), scale=2, bg=(255, 255, 255))
    for y in range(0, h, step):
        bm.line(0, y, w - 1, y, (40, 40, 220), 1, 0.52)
        bm.draw_text(6, y + 3, str(y), (0, 0, 180), scale=2, bg=(255, 255, 255))
        bm.draw_text(w - 58, y + 3, str(y), (0, 0, 180), scale=2, bg=(255, 255, 255))
    bm.save(out_png, fmt="png")
    return w, h


def render_osm_reference_map(
    ctx: dict,
    bbox_xz: tuple[float, float, float, float],
    out_png: Path | str,
    width: int = 1600,
    step_m: float = 50.0,
    extra_points: list[tuple[float, float, str]] | None = None,
) -> None:
    """Plot OSM roads & buildings inside (min_x, max_x, min_z, max_z) with metre grid."""
    min_x, max_x, min_z, max_z = bbox_xz
    span_x = max_x - min_x
    span_z = max_z - min_z
    scale = width / span_x
    height = max(200, int(round(span_z * scale)))
    bm = Bitmap(width, height, bg=(248, 249, 246))

    def to_px(x: float, z: float) -> tuple[float, float]:
        return ((x - min_x) * scale, (z - min_z) * scale)

    # Coordinate grid
    gx = math.ceil(min_x / step_m) * step_m
    while gx <= max_x:
        px, _ = to_px(gx, 0)
        bm.line(px, 0, px, height - 1, (215, 220, 215), 1, 0.9)
        bm.draw_text(int(px) + 3, 6, f"{int(gx)}", (90, 95, 90), scale=2, bg=(255, 255, 255))
        gx += step_m
    gz = math.ceil(min_z / step_m) * step_m
    while gz <= max_z:
        _, py = to_px(0, gz)
        bm.line(0, py, width - 1, py, (215, 220, 215), 1, 0.9)
        bm.draw_text(6, int(py) + 3, f"{int(gz)}", (90, 95, 90), scale=2, bg=(255, 255, 255))
        gz += step_m

    # Roads
    for rd in ctx.get("roads", []):
        if rd.get("source", "osm") != "osm":
            continue
        pts = rd.get("pts", [])
        if not any(min_x - 30 <= x <= max_x + 30 and min_z - 30 <= z <= max_z + 30 for x, z in pts):
            continue
        cls = rd.get("cls", "residential")
        col = (200, 120, 50) if cls == "construction" else (110, 120, 130) if cls != "path" else (180, 175, 160)
        th = 4 if cls in ("trunk", "primary", "secondary") else 2 if cls in ("tertiary", "residential", "construction") else 1
        bm.polyline([to_px(x, z) for x, z in pts], col, thickness=th)

    # Buildings
    for b in ctx.get("buildings", []):
        pts = b.get("pts", [])
        if not pts:
            continue
        if not any(min_x <= x <= max_x and min_z <= z <= max_z for x, z in pts):
            continue
        col = (210, 110, 30) if b.get("k") == "construction" else (55, 95, 165)
        bm.polyline([to_px(x, z) for x, z in pts], col, thickness=2, closed=True)

    if extra_points:
        for x, z, label in extra_points:
            px, py = to_px(x, z)
            bm.circle(px, py, 6, (210, 20, 20), fill=True)
            bm.draw_text(int(px) + 8, int(py) - 6, label, (160, 0, 0), scale=2, bg=(255, 255, 255))

    bm.save(out_png, fmt="png")


def render_alignment_crosscheck(
    src_img: Path | str,
    tf: dict,
    out_png: Path | str,
    *,
    osm_roads: list[dict] = (),
    osm_buildings: list[dict] = (),
    dev_roads: list[dict] = (),
    dev_footprints: list[list[list[float]]] = (),
    fit_gcps: list = (),
    check_gcps: list = (),
    max_px: int = 1800,
) -> None:
    """
    Projects OSM roads (cyan), OSM buildings (blue), developer roads (magenta),
    digitised developer footprints (red/lime), fit GCPs (green), and held-out
    check GCPs (orange) directly onto the source site-plan image.
    """
    orig = Bitmap.from_image(src_img)
    ow, oh = orig.width, orig.height
    if max(ow, oh) > max_px:
        bm = Bitmap.from_image(src_img, max_px=max_px)
        s = bm.width / ow
    else:
        bm = orig
        s = 1.0

    def xz_to_px(x: float, z: float) -> tuple[float, float]:
        u, v = inv_tf(tf, x, z)
        return (u * s, v * s)

    # OSM roads (cyan)
    for rd in osm_roads:
        if rd.get("source", "osm") != "osm":
            continue
        pts = [xz_to_px(x, z) for x, z in rd.get("pts", [])]
        if any(-50 <= u <= bm.width + 50 and -50 <= v <= bm.height + 50 for u, v in pts):
            col = (0, 210, 240) if rd.get("cls") != "path" else (120, 220, 220)
            bm.polyline(pts, col, thickness=2 if rd.get("cls") != "path" else 1, alpha=0.88)

    # OSM buildings (blue)
    for b in osm_buildings:
        pts = [xz_to_px(x, z) for x, z in b.get("pts", [])]
        if any(-30 <= u <= bm.width + 30 and -30 <= v <= bm.height + 30 for u, v in pts):
            col = (255, 165, 0) if b.get("k") == "construction" else (30, 80, 255)
            bm.polyline(pts, col, thickness=2, alpha=0.9, closed=True)

    # Developer roads (magenta)
    for rd in dev_roads:
        pts = [xz_to_px(x, z) for x, z in rd.get("pts", [])]
        bm.polyline(pts, (220, 0, 200), thickness=2, alpha=0.85)

    # Digitised developer building footprints (red)
    for fp in dev_footprints:
        pts = [xz_to_px(x, z) for x, z in fp]
        bm.polyline(pts, (235, 25, 25), thickness=2, alpha=0.92, closed=True)

    # GCP markers
    for (u, v), _dst, label in fit_gcps:
        bm.circle(u * s, v * s, 6, (20, 180, 40), fill=True)
        bm.circle(u * s, v * s, 7, (255, 255, 255), fill=False)
        bm.draw_text(int(u * s) + 9, int(v * s) - 6, label, (10, 120, 25), scale=1, bg=(255, 255, 255))
    for (u, v), _dst, label in check_gcps:
        bm.circle(u * s, v * s, 6, (255, 120, 0), fill=True)
        bm.circle(u * s, v * s, 7, (0, 0, 0), fill=False)
        bm.draw_text(int(u * s) + 9, int(v * s) - 6, label, (190, 75, 0), scale=1, bg=(255, 255, 255))

    bm.save(out_png, fmt="png")


# ---------------------------------------------------------------------------
# Geometry & Overlap Checks
# ---------------------------------------------------------------------------

def point_in_polygon(px: float, pz: float, poly: list[list[float]] | list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, zi = poly[i]
        xj, zj = poly[j]
        if ((zi > pz) != (zj > pz)) and (px < (xj - xi) * (pz - zi) / ((zj - zi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def _seg_intersect(a, b, c, d) -> bool:
    def ccw(p1, p2, p3):
        return (p3[1] - p1[1]) * (p2[0] - p1[0]) > (p2[1] - p1[1]) * (p3[0] - p1[0])
    return ccw(a, c, d) != ccw(b, c, d) and ccw(a, b, c) != ccw(a, b, d)


def check_polygon_overlap(poly_a: list, poly_b: list) -> bool:
    """Fast exact check whether two 2D polygons share interior area / intersect."""
    # Quick bbox rejection
    ax0 = min(p[0] for p in poly_a)
    ax1 = max(p[0] for p in poly_a)
    az0 = min(p[1] for p in poly_a)
    az1 = max(p[1] for p in poly_a)
    bx0 = min(p[0] for p in poly_b)
    bx1 = max(p[0] for p in poly_b)
    bz0 = min(p[1] for p in poly_b)
    bz1 = max(p[1] for p in poly_b)
    if ax1 < bx0 or bx1 < ax0 or az1 < bz0 or bz1 < az0:
        return False
    na, nb = len(poly_a), len(poly_b)
    for i in range(na):
        a0, a1 = poly_a[i], poly_a[(i + 1) % na]
        for j in range(nb):
            b0, b1 = poly_b[j], poly_b[(j + 1) % nb]
            if _seg_intersect(a0, a1, b0, b1):
                return True
    if point_in_polygon(poly_a[0][0], poly_a[0][1], poly_b):
        return True
    if point_in_polygon(poly_b[0][0], poly_b[0][1], poly_a):
        return True
    return False


def polygon_centroid(poly: list) -> tuple[float, float]:
    n = len(poly)
    area2 = cx = cz = 0.0
    for i in range(n):
        x0, z0 = poly[i]
        x1, z1 = poly[(i + 1) % n]
        cross = x0 * z1 - x1 * z0
        area2 += cross
        cx += (x0 + x1) * cross
        cz += (z0 + z1) * cross
    if abs(area2) < 1e-6:
        return (sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n)
    return (cx / (3.0 * area2), cz / (3.0 * area2))


def polygon_area(poly: list) -> float:
    s = 0.0
    n = len(poly)
    for i in range(n):
        x0, z0 = poly[i]
        x1, z1 = poly[(i + 1) % n]
        s += x0 * z1 - x1 * z0
    return abs(s) * 0.5


def min_area_rect(points: list[tuple[float, float]]) -> tuple[list[tuple[float, float]], float, float, float]:
    """
    Compute minimum-area bounding rectangle of 2D points using convex hull
    rotating calipers. Returns (4 corners, width, depth, angle_deg).
    """
    pts = sorted(set(points))
    if len(pts) < 3:
        xs = [p[0] for p in pts]
        zs = [p[1] for p in pts]
        x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
        return ([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], x1 - x0, z1 - z0, 0.0)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]

    best_area = float("inf")
    best = None
    nh = len(hull)
    for i in range(nh):
        x0, y0 = hull[i]
        x1, y1 = hull[(i + 1) % nh]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        if ln < 1e-9:
            continue
        ux, uy = dx / ln, dy / ln
        vx, vy = -uy, ux
        us = [p[0] * ux + p[1] * uy for p in hull]
        vs = [p[0] * vx + p[1] * vy for p in hull]
        u0, u1 = min(us), max(us)
        v0, v1 = min(vs), max(vs)
        area = (u1 - u0) * (v1 - v0)
        if area < best_area:
            best_area = area
            c0 = (u0 * ux + v0 * vx, u0 * uy + v0 * vy)
            c1 = (u1 * ux + v0 * vx, u1 * uy + v0 * vy)
            c2 = (u1 * ux + v1 * vx, u1 * uy + v1 * vy)
            c3 = (u0 * ux + v1 * vx, u0 * uy + v1 * vy)
            w = u1 - u0
            d = v1 - v0
            ang = math.degrees(math.atan2(uy, ux))
            best = ([c0, c1, c2, c3], w, d, ang)
    assert best is not None
    return best
