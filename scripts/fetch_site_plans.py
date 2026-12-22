#!/usr/bin/env python3
"""
Downloads and optimizes all directly accessible official developer site plans
and masterplans into public/site-plans/ (committed to the repository so GitHub
Pages serves them directly without requiring local scratch files).

High-resolution originals and PDF brochures are downloaded into an optional
working directory (--work-dir) for accurate georeferencing & digitisation.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT_DIR = REPO / "public" / "site-plans"
DEFAULT_WORK = Path(
    "/Users/cenzwong/.gemini/antigravity/brain/740e7403-d798-419d-ae0a-0f13cdf5246f/scratch"
)

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# (filename in work_dir, url, optional out_jpg in public/site-plans/, max_px, quality)
DOWNLOADS: list[tuple[str, str, str | None, int, int]] = [
    # Village 2: Barratt Willow Grove
    (
        "barratt_r8_r9.png",
        "https://www.barratthomes.co.uk/-/media/divisions/bh-northampton/developments/willow-grove-dev001355/3dsp_wixams_r8-r9_site-may25.png",
        "barratt_r8_r9.jpg",
        2048,
        84,
    ),
    (
        "barratt_r8_r9_key.png",
        "https://www.barratthomes.co.uk/-/media/divisions/bh-northampton/developments/willow-grove-dev001355/newkeyr826.png",
        "barratt_r8_r9_key.jpg",
        1600,
        85,
    ),
    (
        "barratt_31_2b.png",
        "https://www.barratthomes.co.uk/-/media/divisions/bh-northampton/developments/willow-grove-dev001355/312bsiteplan.png",
        "barratt_31_2b.jpg",
        2048,
        84,
    ),
    # Village 2: David Wilson Homes & Barratt Homes (Bedford Borough Tier-1 Approved Planning PDFs)
    (
        "dwh_20_02603_v008b.pdf",
        "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=nOaXUjeWRhenrI0mjWSCng%3d%3d&name=20+02603+MAR+V008B.pdf",
        "david_wilson_barratt_willow_grove_overall.jpg",
        2048,
        85,
    ),
    (
        "dwh_20_02603_v009b.pdf",
        "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=gUlHU29cw%2ftXzC1afrMi6w%3d%3d&name=20+02603+MAR+V009B.pdf",
        "david_wilson_willow_grove_r1a.jpg",
        2048,
        85,
    ),
    (
        "dwh_20_02603_v010b.pdf",
        "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=8aC4w938zp7vfLUxnRgbbg%3d%3d&name=20+02603+MAR+V010B.pdf",
        "david_wilson_willow_grove_r6_r7.jpg",
        2048,
        85,
    ),
    (
        "dwh_20_02603_v011b.pdf",
        "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=E9brRnmhH7xnXvwU3rHhuQ%3d%3d&name=20+02603+MAR+V011B.pdf",
        "david_wilson_barratt_r8_r9_approved.jpg",
        2048,
        85,
    ),
    (
        "dwh_23_01616_v02a.pdf",
        "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=%2fblkFZi1%2fmwZs6PS1fBYcA%3d%3d&name=23+01616+M73+V02A..pdf",
        "david_wilson_barratt_willow_grove_2024.jpg",
        2048,
        85,
    ),
    # Village 3: Tilia & Hopkins Greenway View
    (
        "tilia_hopkins_greenway_view_joint.jpg",
        "https://www.hopkinshomes.co.uk/media/kbch2doy/greenway-view-site-map-clean-2.jpg",
        "tilia_hopkins_greenway_view_joint.jpg",
        2048,
        84,
    ),
    (
        "greenway_hopkins_brochure.pdf",
        "https://www.hopkinshomes.co.uk/media/wywe3c4k/tilia-homes-at-hopkins-brochure.pdf",
        None,
        0,
        0,
    ),
    (
        "greenway_tilia_brochure.pdf",
        "https://www.tiliahomes.co.uk/media/fgrexemy/149600053-tilia-split-brouchure-web-only_organized.pdf",
        None,
        0,
        0,
    ),
    # Village 3: Abbey New Homes Royal Gardens (Phases 1 & 2 vector SVG)
    (
        "abbey_royal_gardens_ph1_2.svg",
        "https://www.abbeynewhomes.co.uk/wp-content/uploads/2021/12/06253-03-Abbey-Homes-Royal-Gardens-Ph1_2-SVG-1.svg",
        None,
        0,
        0,
    ),
    # Village 3: Taylor Wimpey Cromwell Place Phase 1 & 2
    (
        "taylor_wimpey_cromwell_ph1.jpg",
        "https://www.taylorwimpey.co.uk/-/twdxmedia/Images/Business-Units/South-Midlands/Sales/Cromwell-Place/Cromwell-Place-web_siteplan.jpg",
        "taylor_wimpey_cromwell_ph1.jpg",
        2048,
        84,
    ),
    (
        "taylor_wimpey_cromwell_ph2.png",
        "https://www.taylorwimpey.co.uk/-/twdxmedia/Images/Business-Units/South-Midlands/Sales/Cromwell-Place/Cromwel-Place-Phase-2-Siteplan-WEB-%281%29.png",
        "taylor_wimpey_cromwell_ph2.jpg",
        2048,
        84,
    ),
    # Village 3: Vistry / Amplius Parcel 3.2 North (Bedfordshire Archives PDFs)
    (
        "BorBPC65-4-20a.pdf",
        "https://bedsarchivescat.bedford.gov.uk/docs/BorBPC65-4-20a.pdf",
        None,
        0,
        0,
    ),
    (
        "BorBPC65-4-20b.pdf",
        "https://bedsarchivescat.bedford.gov.uk/docs/BorBPC65-4-20b.pdf",
        None,
        0,
        0,
    ),
    (
        "BorBPC65-4-20c.pdf",
        "https://bedsarchivescat.bedford.gov.uk/docs/BorBPC65-4-20c.pdf",
        None,
        0,
        0,
    ),
    (
        "BorBPC65-4-20d.pdf",
        "https://bedsarchivescat.bedford.gov.uk/docs/BorBPC65-4-20d.pdf",
        None,
        0,
        0,
    ),
    # Village 4: Bellway Homes Brook Meadows
    (
        "bellway_brook_meadows.webp",
        "https://cms.bellway.co.uk/media/resized-images/division/northern-home-counties/brook-meadows/siteplans/_huge/3213670/Brook_Meadows_Site_Plan_2026-05-01-144111_pfcj.webp",
        "bellway_brook_meadows.jpg",
        2048,
        84,
    ),
    (
        "bellway_bpha_brochure.pdf",
        "https://d2xokewp4q7xcs.cloudfront.net/properties/1746011254_Brook_Meadows_Wixams_brochure_%28April_2025%29.pdf",
        None,
        0,
        0,
    ),
    # Town-Wide Masterplans
    (
        "wixams_masterplan_2016.jpg",
        "https://www.wixams.town/wp-content/uploads/2026/06/Wixams-Masterplan-Map-2016-scaled.jpg",
        "wixams_masterplan_2016.jpg",
        2048,
        82,
    ),
    (
        "wixams_s106_sports_2025.jpg",
        "https://www.wixams.town/wp-content/uploads/2026/06/S106-Renegotiation-Sports-and-Pitch-Provision-Map-scaled.jpg",
        "wixams_s106_sports_2025.jpg",
        2048,
        82,
    ),
]


def download_file(url: str, dst: Path) -> bool:
    cmd = ["curl", "-sS", "-L", "--fail", "-m", "45", "-A", UA, "-o", str(dst), url]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 92:
        # Fallback to HTTP/1.1 for servers with HTTP/2 stream errors (e.g. abbeynewhomes.co.uk)
        cmd = ["curl", "-sS", "--http1.1", "-L", "--fail", "-m", "45", "-A", UA, "-o", str(dst), url]
        res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"  FAIL ({res.returncode}): {url}\n       {res.stderr.strip()}")
        if dst.exists():
            dst.unlink()
        return False
    return dst.exists() and dst.stat().st_size > 100


def convert_to_jpg(src: Path, dst: Path, max_px: int, quality: int) -> None:
    cmd = [
        "sips",
        "-s", "format", "jpeg",
        "-s", "formatOptions", str(quality),
        "-Z", str(max_px),
        str(src),
        "--out", str(dst),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def get_dims(path: Path) -> str:
    res = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)], capture_output=True, text=True)
    w = h = "?"
    for line in res.stdout.splitlines():
        if "pixelWidth:" in line:
            w = line.split(":")[-1].strip()
        elif "pixelHeight:" in line:
            h = line.split(":")[-1].strip()
    return f"{w}x{h}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--work-dir", type=Path, default=DEFAULT_WORK)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    work = args.work_dir
    work.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    has_sips = shutil.which("sips") is not None
    if not has_sips:
        print("ERROR: macOS sips not found", file=sys.stderr)
        sys.exit(1)

    for work_name, url, out_name, max_px, quality in DOWNLOADS:
        src = work / work_name
        if args.force or not src.exists() or src.stat().st_size == 0:
            print(f"Downloading {work_name}...")
            ok = download_file(url, src)
            if not ok:
                continue
        else:
            print(f"Cached {work_name} ({src.stat().st_size/1024:.0f} KB)")

        if work_name == "abbey_royal_gardens_ph1_2.svg":
            svg_dst = OUT_DIR / work_name
            shutil.copy2(src, svg_dst)
            print(f"  -> Copied SVG to {svg_dst.relative_to(REPO)} ({svg_dst.stat().st_size/1024:.1f} KB)")
            continue

        if out_name:
            dst = OUT_DIR / out_name
            convert_to_jpg(src, dst, max_px, quality)
            print(f"  -> {dst.relative_to(REPO)} ({dst.stat().st_size/1024:.1f} KB, {get_dims(dst)}) [orig {get_dims(src)}]")

    print("\nSummary of public/site-plans/:")
    total = 0
    for f in sorted(OUT_DIR.iterdir()):
        if f.is_file():
            sz = f.stat().st_size
            total += sz
            print(f"  {f.name:40s} {sz/1024:7.1f} KB  {get_dims(f) if f.suffix != '.svg' else 'SVG'}")
    print(f"Total: {total/1024/1024:.2f} MB")


if __name__ == "__main__":
    main()
