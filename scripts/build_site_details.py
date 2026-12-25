#!/usr/bin/env python3
"""
Deterministic publisher for Wixams site-plan garden & landscape details.
Reads data-src/digitised/site_details_digitised.json and writes compact
public/data/site-details.json.
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "data-src" / "digitised" / "site_details_digitised.json"
DST = REPO / "public" / "data" / "site-details.json"


def main() -> None:
    if not SRC.exists():
        raise FileNotFoundError(f"Missing canonical site details source: {SRC}")
    data = json.loads(SRC.read_text(encoding="utf-8"))
    DST.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    counts = data.get("metadata", {}).get("counts", {})
    print(f"Published {DST.relative_to(REPO)} ({DST.stat().st_size / 1024:.1f} KB) — {counts}")


if __name__ == "__main__":
    main()
