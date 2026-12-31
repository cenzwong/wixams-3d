#!/usr/bin/env python3
"""
Documents the committed raster & vector site-plan overlays under
public/site-plans/. To download or refresh assets from live official developer
sources, run scripts/fetch_site_plans.py instead.
"""

from __future__ import annotations

from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent / "public" / "site-plans"


def main() -> None:
    if not OUT_DIR.exists():
        print("public/site-plans/ is missing — run python3 scripts/fetch_site_plans.py")
        return
    files = sorted(f for f in OUT_DIR.iterdir() if f.is_file())
    total = sum(f.stat().st_size for f in files)
    print(f"Committed overlays under public/site-plans/: {len(files)} files ({total / 1024 / 1024:.2f} MB)")
    for f in files:
        print(f"  - {f.name} ({f.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
