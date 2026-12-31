#!/usr/bin/env python3
"""
Semantic comparator for generated Wixams 3D datasets (JSON, GeoJSON, Markdown).

Usage:
    python3 scripts/compare_data.py A_DIR_OR_FILE B_DIR_OR_FILE

Tolerances:
  - Keys named `lat`/`lon` (and numbers inside `[lon, lat]` coordinate arrays of
    `.geojson` files): abs tol 2e-6
  - All other numbers: abs tol 0.011
  - Strings, booleans, nulls, object keys, array lengths: exact match
  - Markdown (`.md`) files: exact text match
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

MAX_DIFFS = 20
LL_TOL = 2e-6
NUM_TOL = 0.011


def _is_num(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _compare_json(a: Any, b: Any, path: str, *, is_geojson: bool, in_coords: bool, diffs: list[str]) -> None:
    if len(diffs) >= MAX_DIFFS:
        return
    if _is_num(a) and _is_num(b):
        key = path.rsplit("/", 1)[-1].split("[", 1)[0]
        tol = LL_TOL if (key in ("lat", "lon") or (is_geojson and in_coords)) else NUM_TOL
        if abs(float(a) - float(b)) > tol:
            diffs.append(f"{path}: {a!r} != {b!r} (diff={abs(float(a) - float(b)):.6g}, tol={tol})")
        return
    if type(a) is not type(b):
        diffs.append(f"{path}: type {type(a).__name__} ({a!r}) != {type(b).__name__} ({b!r})"[:180])
        return
    if isinstance(a, dict):
        ka, kb = set(a.keys()), set(b.keys())
        for k in sorted(ka - kb):
            if len(diffs) < MAX_DIFFS:
                diffs.append(f"{path}/{k}: missing in B")
        for k in sorted(kb - ka):
            if len(diffs) < MAX_DIFFS:
                diffs.append(f"{path}/{k}: missing in A")
        for k in sorted(ka & kb):
            next_coords = in_coords or (is_geojson and k == "coordinates")
            _compare_json(a[k], b[k], f"{path}/{k}", is_geojson=is_geojson, in_coords=next_coords, diffs=diffs)
        return
    if isinstance(a, list):
        if len(a) != len(b):
            diffs.append(f"{path}: length {len(a)} != {len(b)}")
            return
        for i, (x, y) in enumerate(zip(a, b)):
            _compare_json(x, y, f"{path}[{i}]", is_geojson=is_geojson, in_coords=in_coords, diffs=diffs)
            if len(diffs) >= MAX_DIFFS:
                return
        return
    if a != b:
        diffs.append(f"{path}: {a!r} != {b!r}"[:180])


def compare_files(pa: Path, pb: Path, label: str = "") -> list[str]:
    prefix = f"{label}: " if label else ""
    if not pa.exists() or not pb.exists():
        return [f"{prefix}missing file ({pa.exists()} vs {pb.exists()})"]
    suffix = pa.suffix.lower()
    if suffix in (".json", ".geojson"):
        da = json.loads(pa.read_text(encoding="utf-8"))
        db = json.loads(pb.read_text(encoding="utf-8"))
        diffs: list[str] = []
        _compare_json(da, db, prefix.rstrip(": "), is_geojson=(suffix == ".geojson"), in_coords=False, diffs=diffs)
        return diffs
    ta = pa.read_text(encoding="utf-8")
    tb = pb.read_text(encoding="utf-8")
    if ta == tb:
        return []
    la, lb = ta.splitlines(), tb.splitlines()
    diffs = []
    for i in range(max(len(la), len(lb))):
        xa = la[i] if i < len(la) else "<EOF>"
        xb = lb[i] if i < len(lb) else "<EOF>"
        if xa != xb:
            diffs.append(f"{prefix}line {i + 1}: {xa!r} != {xb!r}"[:180])
            if len(diffs) >= MAX_DIFFS:
                break
    return diffs


def compare_paths(pa: Path, pb: Path) -> list[str]:
    if pa.is_file() and pb.is_file():
        return compare_files(pa, pb, pa.name)
    if pa.is_dir() and pb.is_dir():
        files_a = {p.relative_to(pa).as_posix() for p in pa.rglob("*") if p.is_file()}
        files_b = {p.relative_to(pb).as_posix() for p in pb.rglob("*") if p.is_file()}
        diffs: list[str] = []
        for rel in sorted(files_a - files_b):
            diffs.append(f"{rel}: missing in B")
        for rel in sorted(files_b - files_a):
            diffs.append(f"{rel}: missing in A")
        for rel in sorted(files_a & files_b):
            diffs.extend(compare_files(pa / rel, pb / rel, rel))
            if len(diffs) >= MAX_DIFFS:
                break
        return diffs[:MAX_DIFFS]
    return [f"Cannot compare {pa} and {pb} (must both be files or both be directories)"]


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: python3 scripts/compare_data.py A_DIR_OR_FILE B_DIR_OR_FILE", file=sys.stderr)
        return 2
    diffs = compare_paths(Path(sys.argv[1]), Path(sys.argv[2]))
    if diffs:
        for d in diffs[:MAX_DIFFS]:
            print(d)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
