#!/usr/bin/env python3
"""Generate a local visual review of source plans and the shared map geometry."""
import html
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/qa/alignment-overlays.html"
CASES = [
    ("Corner house · Plot 476", "barratt_31_1b", "barratt_31_1b.jpg",
     "v2-barratt-31-1b-sales", ["V2-BARRATT-476"]),
    ("Terrace · R8 Plots 290–295", "barratt_r8_r9", "barratt_r8_r9.jpg",
     "v2-barratt-r8r9-2025-sales", [f"V2-BARRATT-R8-{n}" for n in range(290, 296)]),
    ("Shared roof · Plots 481–482", "barratt_31_2b", "barratt_31_2b.jpg",
     "v2-barratt-31-2b-sales", ["V2-BARRATT-31P2-10"]),
    ("R8 courts · 185, 186 and 188–193", "barratt_r8_r9", "barratt_r8_r9.jpg",
     "v2-barratt-r8r9-2025-sales",
     [f"V2-BARRATT-{n}" for n in [185, 186, 188, 189, 190, 191, 192, 193]]),
    ("R8 courts · 148–153", "barratt_r8_r9", "barratt_r8_r9.jpg",
     "v2-barratt-r8r9-2025-sales", [f"V2-BARRATT-{n}" for n in range(148, 154)]),
    ("R8 courts · 154 and 156–162", "barratt_r8_r9", "barratt_r8_r9.jpg",
     "v2-barratt-r8r9-2025-sales",
     [f"V2-BARRATT-{n}" for n in [154, 156, 157, 158, 159, 160, 161, 162]]),
    ("R8 courts · 163–170", "barratt_r8_r9", "barratt_r8_r9.jpg",
     "v2-barratt-r8r9-2025-sales", [f"V2-BARRATT-{n}" for n in range(163, 171)]),
    ("R8 courts · 195–202 and 204", "barratt_r8_r9", "barratt_r8_r9.jpg",
     "v2-barratt-r8r9-2025-sales",
     [f"V2-BARRATT-{n}" for n in [195, 196, 197, 198, 199, 200, 201, 202, 204]]),
    ("R8 courts · 132–147", "barratt_r8_r9", "barratt_r8_r9.jpg",
     "v2-barratt-r8r9-2025-sales", [f"V2-BARRATT-{n}" for n in range(132, 148)]),
    ("R8 courts · 123–131", "barratt_r8_r9", "barratt_r8_r9.jpg",
     "v2-barratt-r8r9-2025-sales",
     ["V2-BARRATT-123", "V2-BARRATT-124"] + [f"V2-BARRATT-R8-{n}" for n in range(125, 132)]),
    ("R8 courts · 214–219 and 222–224", "barratt_r8_r9", "barratt_r8_r9.jpg",
     "v2-barratt-r8r9-2025-sales",
     [f"V2-BARRATT-{n}" for n in [214, 215, 216, 217, 218, 219, 222, 223, 224]]),
    ("R8 courts · 234–244", "barratt_r8_r9", "barratt_r8_r9.jpg",
     "v2-barratt-r8r9-2025-sales",
     [f"V2-BARRATT-{n}" for n in [234, 235, 236, 237, 238, 239, 240, 241]]
     + [f"V2-BARRATT-R8-{n}" for n in [242, 243, 244]]),
]


def read(path):
    return json.loads((ROOT / path).read_text())


def to_pixel(point, transform):
    a, b, tx, ty = (transform[k] for k in ("a", "b", "tx", "ty"))
    d = a*a + b*b
    if not d:
        raise ValueError("Invalid source transform")
    x, z = point[0] - tx, point[1] - ty
    return ((a*x + b*z)/d, (-b*x + a*z)/d)


def points_text(points, transform):
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in
                    (to_pixel(p, transform) for p in points))


def frame(asset, transform, bounds, features, show):
    x, y, w, h = bounds
    shapes = []
    if show:
        for kind, pts in features:
            shapes.append(f'<polygon class="{kind}" points="{points_text(pts, transform)}"/>')
    return (f'<svg role="img" aria-label="Source plan {"with" if show else "without"} map overlay" '
            f'viewBox="{x:.2f} {y:.2f} {w:.2f} {h:.2f}" '
            f'xmlns="http://www.w3.org/2000/svg">'
            f'<image href="../../public/site-plans/{asset}" x="0" y="0" '
            f'width="{transform["_width"]}" height="{transform["_height"]}"/>'
            + "".join(shapes) + '</svg>')


def main():
    transforms = read("scripts/developer_plans_locked.json")["transforms"]
    inventory = {p["id"]: p for p in read("public/data/site-plan-inventory.json")["plans"]}
    plots = read("public/data/willow-grove-plots.json")["plots"] + read("public/data/developer-plans.json")["plots"]
    details = read("public/data/site-details.json")
    sections = []
    for title, key, asset, plan_id, ids in CASES:
        plan = inventory[plan_id]
        width, height = plan["overlayAsset"]["imageSize"]
        transform = dict(transforms[key], _width=width, _height=height)
        selected = [p for p in plots if p["id"] in ids]
        if len(selected) != len(ids):
            raise ValueError(f"Missing target in {title}")
        features = [("roof", p["footprint"]) for p in selected]
        for g in details["gardens"]:
            if (g.get("sitePlanId") == plan_id and g.get("plotId") in ids
                    and g.get("reviewStatus") == "indicative"):
                features.append(("garden", g["pts"]))
        for p in details["driveways"]:
            if p.get("sitePlanId") == plan_id and p.get("plotId") in ids:
                features.append(("parking", p["pts"]))
        pixels = [to_pixel(p, transform) for _, pts in features for p in pts]
        xs, ys = zip(*pixels)
        scale = (transform["a"]**2 + transform["b"]**2)**0.5
        views = []
        for label, padding in (("Context", 12), ("Detail", 2)):
            pad = padding / scale
            x0, y0 = max(0, min(xs)-pad), max(0, min(ys)-pad)
            x1, y1 = min(width, max(xs)+pad), min(height, max(ys)+pad)
            if x1 <= x0 or y1 <= y0:
                raise ValueError(f"Target outside source image: {title}")
            bounds = (x0, y0, x1-x0, y1-y0)
            views.append(f'<h3>{label}</h3><div class="pair">'
                         + ''.join(f'<figure><figcaption>{caption}</figcaption>'
                                   + frame(asset, transform, bounds, features, show)
                                   + '</figure>' for caption, show in
                                   (("Source plan", False), ("Map geometry", True)))
                         + '</div>')
        anchor = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
        sections.append(f'<section id="{html.escape(anchor)}"><h2>{html.escape(title)}</h2>'
                        f'<p>{html.escape(plan["title"])} · '
                        f'{html.escape(", ".join(ids))}</p>{"".join(views)}</section>')
    page = '''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Alignment review</title>
<style>
body{font:16px/1.5 system-ui,sans-serif;max-width:1200px;margin:auto;padding:20px;color:#182b36;background:#f4f7f8}
section{background:white;border:1px solid #ccd7db;border-radius:12px;padding:18px;margin:20px 0}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
figure{margin:0;min-width:0}figcaption{font-weight:600}svg{width:100%;height:auto;background:#e5e9ec;display:block}
polygon{vector-effect:non-scaling-stroke;stroke-width:2;fill-opacity:.12}
.roof{stroke:#d12b29;fill:#d12b29}.garden{stroke:#087c3f;fill:#087c3f}.parking{stroke:#1768c4;fill:#1768c4}
@media(max-width:600px){.pair{grid-template-columns:1fr}}
</style>
<h1>Alignment review</h1>
<p>Red outlines show roofs, green shows indicative private gardens, and blue shows mapped parking.
Withheld boundaries are deliberately omitted. The two views use identical crops.
These are visual checks against illustrative plans, not a land survey.</p>
''' + "".join(sections) + '</html>\n'
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page)


if __name__ == "__main__":
    main()
