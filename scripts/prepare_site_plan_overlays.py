#!/usr/bin/env python3
"""
Prepares lightweight, local-only georeferenced raster overlays under
public/site-plans/ (gitignored so copyrighted third-party plans are NEVER
committed to the public repository).

Converts scratch images to max-2048px JPEGs using Pillow (if installed) or
macOS `sips` as fallback. Users on GitHub Pages without local files can still
inspect plan extents, GCP residuals, and drop in any downloaded official drawing
via the in-app "Load local image..." button.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRATCH = Path("/Users/cenzwong/.gemini/antigravity/brain/cb7f3ebc-1e00-4aa9-9d6b-f480ed220620/scratch")
OUT_DIR = REPO / "public" / "site-plans"

ASSETS = [
    ("barratt_31_1b.png", "barratt_31_1b.jpg", 2048),
    ("barratt_31_2b.png", "barratt_31_2b.jpg", 2048),
    ("wixams_masterplan_2025.jpeg", "wixams_masterplan_2025.jpg", 2048),
]


def convert_with_sips(src: Path, dst: Path, max_px: int) -> None:
    cmd = [
        "sips",
        "-s", "format", "jpeg",
        "-s", "formatOptions", "80",
        "-Z", str(max_px),
        str(src),
        "--out", str(dst),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def convert_with_pil(src: Path, dst: Path, max_px: int) -> None:
    from PIL import Image
    with Image.open(src) as im:
        im = im.convert("RGB")
        im.thumbnail((max_px, max_px))
        im.save(dst, "JPEG", quality=82, optimize=True)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    has_sips = shutil.which("sips") is not None
    try:
        import PIL  # noqa: F401
        has_pil = True
    except ImportError:
        has_pil = False

    if not has_pil and not has_sips:
        print("Neither Pillow nor sips is available — skipping local overlay generation.")
        return

    for src_name, dst_name, max_px in ASSETS:
        src = SCRATCH / src_name
        dst = OUT_DIR / dst_name
        if not src.exists():
            print(f"SKIP missing scratch asset: {src}")
            continue
        if has_pil:
            convert_with_pil(src, dst, max_px)
        else:
            convert_with_sips(src, dst, max_px)
        print(f"Prepared {dst.relative_to(REPO)} ({dst.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
