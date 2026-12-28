#!/usr/bin/env python3
"""
Deterministic end-to-end data regeneration pipeline for Wixams 3D.

Runs (with PYTHONHASHSEED=0):
  1. scripts/build_data.py
  2. scripts/realign_barratt_2b.py
  3. scripts/apply_unified_layout.py
  4. scripts/finalize_sources_summary.py
  5. scripts/build_site_plan_inventory.py
  6. scripts/qa_road_topology.py (when present)

Usage:
  python3 scripts/regenerate_data.py          # regenerate outputs in place
  python3 scripts/regenerate_data.py --check  # snapshot outputs, regenerate, compare, ALWAYS restore
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare_data

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"

OUTPUT_SET = [
    "public/data/town-context.json",
    "public/data/willow-grove-plots.json",
    "public/data/developer-plans.json",
    "public/data/site-plan-inventory.json",
    "public/data/sources-summary.json",
    "public/data/site-details.json",
    "public/data/town-zones.geojson",
    "scripts/developer_plans_locked.json",
    "docs/site-plan-inventory.md",
    "docs/qa/home-media-coverage.md",
    "docs/qa/alignment-batches.md",
    "docs/qa/alignment-overlays.html",
    "docs/qa/geometry-conflict-register.md",
]

OPTIONAL_OUTPUTS = [
    "docs/road-topology-report.json",
    "docs/road-topology-report.md",
    "docs/qa/geometry-audit-report.json",
    "docs/qa/geometry-audit-report.md",
]


def active_outputs() -> list[str]:
    outs = list(OUTPUT_SET)
    for rel in OPTIONAL_OUTPUTS:
        if (
            (REPO / rel).exists()
            or (rel.startswith("docs/road-topology") and (SCRIPTS / "qa_road_topology.py").exists())
            or (rel.startswith("docs/qa/geometry-audit") and (SCRIPTS / "qa_geometry_audit.py").exists())
        ):
            outs.append(rel)
    return outs


def run_pipeline() -> None:
    env = os.environ.copy()
    env["PYTHONHASHSEED"] = "0"
    steps = [
        "build_data.py",
        "realign_barratt_2b.py",
        "apply_unified_layout.py",
        "finalize_sources_summary.py",
        "build_site_plan_inventory.py",
        "build_site_details.py",
        "qa_alignment_batches.py",
    ]
    if (SCRIPTS / "qa_road_topology.py").exists():
        steps.append("qa_road_topology.py")
    if (SCRIPTS / "qa_geometry_audit.py").exists():
        steps.append("qa_geometry_audit.py")

    steps.append("build_conflict_register.py")
    steps.append("build_alignment_overlays.py")

    for step in steps:
        print(f"=== Running scripts/{step} ===", flush=True)
        subprocess.run([sys.executable, str(SCRIPTS / step)], cwd=REPO, env=env, check=True)

    subprocess.run(["node", str(SCRIPTS / "build_home_media_coverage.mjs")], cwd=REPO, env=env, check=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Verify committed outputs match clean regeneration")
    args = parser.parse_args()

    if not args.check:
        run_pipeline()
        return 0

    outs = active_outputs()
    diffs: list[str] = []
    with tempfile.TemporaryDirectory(prefix="wixams-data-check-") as td:
        snap = Path(td)
        existed: dict[str, bool] = {}
        for rel in outs:
            src = REPO / rel
            existed[rel] = src.exists()
            if src.exists():
                dst = snap / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)

        try:
            run_pipeline()
            for rel in outs:
                if not existed[rel]:
                    diffs.append(f"{rel}: generated file did not exist before regeneration")
                    continue
                diffs.extend(compare_data.compare_files(snap / rel, REPO / rel, rel))
        finally:
            for rel in outs:
                dst = REPO / rel
                if existed[rel]:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(snap / rel, dst)
                elif dst.exists():
                    dst.unlink()

    if diffs:
        print("\nDATA CHECK FAILED — drift detected:", file=sys.stderr)
        for d in diffs[: compare_data.MAX_DIFFS]:
            print(f"  {d}", file=sys.stderr)
        return 1

    print("\nDATA CHECK PASSED — regenerated outputs match committed files within tolerance.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
