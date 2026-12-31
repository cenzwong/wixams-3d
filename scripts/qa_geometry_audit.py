#!/usr/bin/env python3
"""
Comprehensive geometry, zero-nudge, building overlap, road-surface collision,
and road-graph reachability QA auditor for Wixams 3D.

Writes:
  - docs/qa/geometry-audit-report.json
  - docs/qa/geometry-audit-report.md

Zero external dependencies (pure Python stdlib + scripts/road_clipping.py).
"""

from __future__ import annotations

import json
import math
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import road_clipping as rc

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "public" / "data"
DIGITISED = REPO / "data-src" / "digitised"
OUT_DIR = REPO / "docs" / "qa"
OUT_JSON = OUT_DIR / "geometry-audit-report.json"
OUT_MD = OUT_DIR / "geometry-audit-report.md"

VEH = {
    "trunk", "primary", "secondary", "tertiary", "residential",
    "service", "construction", "planned_primary", "planned_residential",
}


def _footprint_edges(fp: list[list[float]]) -> list[tuple[list[float], list[float]]]:
    ring = fp[:-1] if len(fp) > 2 and fp[0] == fp[-1] else fp
    n = len(ring)
    return [(ring[i], ring[(i + 1) % n]) for i in range(n)]


def check_building_vs_roads(plots: list[dict], roads: list[dict]) -> tuple[list[dict], list[dict]]:
    """
    Full footprint vs. road surface check:
      - Tests BOTH footprint vertices AND footprint edges against buffered segments
      - Reports carriageway overlaps and kerb overlaps (+2.4 m total) separately
    """
    segs = []
    for ri, r in enumerate(roads):
        w = rc.road_width_m(r)
        if not w:
            continue
        kerb_extra = rc.KERB_TOTAL_EXTRA if r.get("cls") in ("trunk", "primary", "secondary", "tertiary", "residential", "planned_primary", "planned_residential") else 0.0
        pts = r.get("pts") or []
        for si in range(len(pts) - 1):
            a, b = pts[si], pts[si + 1]
            half_k = (w + kerb_extra) * 0.5
            sbb = (min(a[0], b[0]) - half_k, max(a[0], b[0]) + half_k, min(a[1], b[1]) - half_k, max(a[1], b[1]) + half_k)
            segs.append((ri, si, a, b, w * 0.5, half_k, sbb, r.get("source", "osm"), r.get("cls"), r.get("id"), r.get("name")))

    carriageway_hits: list[dict] = []
    kerb_only_hits: list[dict] = []

    for p in plots:
        if p.get("geometryAccuracy") == "site_plan_plot_boundary":
            continue
        fp = p.get("footprint")
        if not fp or len(fp) < 3:
            continue
        fbb = rc.bbox_pts(fp, 0.0)
        edges = _footprint_edges(fp)
        worst_cw = None
        worst_kb = None

        for ri, si, a, b, half_w, half_k, sbb, src, cls, rid, rname in segs:
            if not rc.bboxes_overlap(fbb, sbb):
                continue
            # Minimum distance between footprint polygon boundary and road centreline segment
            d_min = min(rc.min_dist_seg_to_seg(ea, eb, a, b) for ea, eb in edges)
            cw_depth = half_w - d_min
            kb_depth = half_k - d_min
            if cw_depth > 0.10:
                if worst_cw is None or cw_depth > worst_cw["depthM"]:
                    worst_cw = {
                        "id": p["id"],
                        "parcel": p.get("parcel"),
                        "sitePlanId": p.get("sitePlanId"),
                        "roadIndex": ri,
                        "segmentIndex": si,
                        "roadId": rid,
                        "roadName": rname,
                        "source": src,
                        "cls": cls,
                        "widthM": round(half_w * 2, 1),
                        "depthM": round(cw_depth, 3),
                    }
            elif kb_depth > 0.10:
                if worst_kb is None or kb_depth > worst_kb["depthM"]:
                    worst_kb = {
                        "id": p["id"],
                        "parcel": p.get("parcel"),
                        "sitePlanId": p.get("sitePlanId"),
                        "roadIndex": ri,
                        "segmentIndex": si,
                        "roadId": rid,
                        "roadName": rname,
                        "source": src,
                        "cls": cls,
                        "depthM": round(kb_depth, 3),
                    }

        if worst_cw:
            carriageway_hits.append(worst_cw)
        elif worst_kb:
            kerb_only_hits.append(worst_kb)

    carriageway_hits.sort(key=lambda x: (-x["depthM"], x["id"]))
    kerb_only_hits.sort(key=lambda x: (-x["depthM"], x["id"]))
    return carriageway_hits, kerb_only_hits


def check_zero_nudge(dp_plots: list[dict]) -> dict:
    """Verify every digitised building passes through with 0.00 m displacement."""
    dp_by_id = {p["id"]: p for p in dp_plots}
    files = ["dwh_digitised.json", "gw_digitised.json", "other_developers_digitised.json", "council_approved_digitised.json"]
    checked = 0
    missing = []
    displaced = []
    max_delta = 0.0

    for fn in files:
        path = DIGITISED / fn
        if not path.exists():
            continue
        raw = json.load(open(path, encoding="utf-8")).get("buildings", [])
        if fn == "dwh_digitised.json":
            from trace_v3 import trace_parcel31_ph2_roofs
            transforms = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]
            trace_parcel31_ph2_roofs(raw, transforms["dwh_barratt_parcel31_ph2"])
        if fn == "gw_digitised.json":
            from trace_v3 import trace_tilia_hartwoods
            transforms = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]
            trace_tilia_hartwoods(raw, transforms["tilia_greenway_view"])
        if fn == "other_developers_digitised.json":
            from trace_v3 import trace_cromwell_ph2_roofs, trace_brook_meadows_block
            transforms = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]
            from trace_v3 import trace_cromwell_phase1_corner
            trace_cromwell_phase1_corner(raw, transforms["taylor_wimpey_ph1"])
            trace_cromwell_ph2_roofs(raw, transforms["taylor_wimpey_ph2"])
            from trace_v3 import trace_parcel31_ph2_roofs
            trace_parcel31_ph2_roofs(raw, transforms["dwh_barratt_parcel31_ph2"])
            trace_brook_meadows_block(raw, transforms["bellway_brook_meadows"])
        for b in raw:
            bid = b["id"]
            out = dp_by_id.get(bid)
            if out is None:
                missing.append({"id": bid, "file": fn})
                continue
            checked += 1
            delta = math.hypot(float(b["x"]) - float(out["x"]), float(b["z"]) - float(out["z"]))
            if delta > max_delta:
                max_delta = delta
            if delta > 0.02:
                displaced.append({"id": bid, "file": fn, "deltaM": round(delta, 4)})

    return {
        "checkedCount": checked,
        "missingIds": missing,
        "displacedOver2cm": displaced,
        "maxDeltaM": round(max_delta, 4),
    }


def check_building_overlaps(plots: list[dict]) -> dict:
    """Compute exact intersection areas for all plot/building pairs."""
    bbs = []
    for p in plots:
        if p.get("geometryAccuracy") == "site_plan_plot_boundary":
            continue
        fp = p.get("footprint")
        if fp and len(fp) >= 3:
            bbs.append((p, rc.bbox_pts(fp, 0.0), rc.polygon_area(fp)))

    genuine: list[dict] = []
    shared_wall: list[dict] = []
    for i in range(len(bbs)):
        pi, bi, ai = bbs[i]
        for j in range(i + 1, len(bbs)):
            pj, bj, aj = bbs[j]
            if not rc.bboxes_overlap(bi, bj):
                continue
            inter = rc.polygon_intersection_area(pi["footprint"], pj["footprint"])
            if inter <= 0.01:
                continue
            min_a = max(1.0, min(ai, aj))
            frac = inter / min_a
            rec = {
                "a": pi["id"],
                "b": pj["id"],
                "areaM2": round(inter, 2),
                "minAreaFrac": round(frac, 3),
                "samePlan": pi.get("sitePlanId") == pj.get("sitePlanId"),
            }
            if inter < 0.5 and frac < 0.05:
                shared_wall.append(rec)
            else:
                genuine.append(rec)

    genuine.sort(key=lambda x: (-x["areaM2"], x["a"], x["b"]))
    return {
        "genuineOverlaps": len(genuine),
        "sharedWallContacts": len(shared_wall),
        "topGenuine": genuine[:40],
    }


def check_road_graph(roads: list[dict], wg_plots: list[dict]) -> dict:
    """
    Build an undirected vehicular road graph with 1.5 m endpoint & T-junction snapping.
    Checks reachability from Plot 476's nearest road (Alder Street) to Rowan Road and
    Bedford Road / Southern Cross, and lists any disconnected plan road components.
    """
    veh = [r for r in roads if r.get("cls") in VEH and len(r.get("pts", [])) >= 2]
    n = len(veh)
    snap_r = 1.5

    # Precompute bboxes for fast adjacency
    bbs = [rc.bbox_pts(r["pts"], snap_r) for r in veh]
    adj: list[set[int]] = [set() for _ in range(n)]

    for i in range(n):
        pi = veh[i]["pts"]
        bi = bbs[i]
        for j in range(i + 1, n):
            if not rc.bboxes_overlap(bi, bbs[j]):
                continue
            pj = veh[j]["pts"]
            connected = False
            # Fast endpoint-to-segment & segment-to-segment check
            for k in range(len(pi) - 1):
                a, b = pi[k], pi[k + 1]
                for m in range(len(pj) - 1):
                    c, d = pj[m], pj[m + 1]
                    if rc.min_dist_seg_to_seg(a, b, c, d) <= snap_r:
                        connected = True
                        break
                if connected:
                    break
            if connected:
                adj[i].add(j)
                adj[j].add(i)

    # Connected components
    comp_id = [-1] * n
    comp_sizes: dict[int, int] = {}
    cid = 0
    for i in range(n):
        if comp_id[i] != -1:
            continue
        q = deque([i])
        comp_id[i] = cid
        cnt = 0
        while q:
            u = q.popleft()
            cnt += 1
            for v in adj[u]:
                if comp_id[v] == -1:
                    comp_id[v] = cid
                    q.append(v)
        comp_sizes[cid] = cnt
        cid += 1

    main_comp = max(comp_sizes.items(), key=lambda kv: kv[1])[0] if comp_sizes else -1

    def nearest_road_idx(x: float, z: float) -> int | None:
        best_i = None
        best_d = 1e9
        for i, r in enumerate(veh):
            pts = r["pts"]
            d = min(rc.dist_pt_seg(x, z, pts[k], pts[k + 1]) for k in range(len(pts) - 1))
            if d < best_d:
                best_d = d
                best_i = i
        return best_i

    p476 = next((p for p in wg_plots if p["id"] == "V2-BARRATT-476"), None)
    p476_reach = {}
    if p476:
        r_idx = nearest_road_idx(float(p476["x"]), float(p476["z"]))
        rowan_idxs = [i for i, r in enumerate(veh) if r.get("name") == "Rowan Road"]
        bedford_idxs = [i for i, r in enumerate(veh) if r.get("name") in ("Bedford Road", "Southern Cross", "Four Acre Drive")]
        alder_idxs = [i for i, r in enumerate(veh) if r.get("name") == "Alder Street"]
        c476 = comp_id[r_idx] if r_idx is not None else -1
        p476_reach = {
            "nearestRoad": veh[r_idx].get("id") or veh[r_idx].get("name") if r_idx is not None else None,
            "inMainComponent": c476 == main_comp,
            "componentSize": comp_sizes.get(c476, 0),
            "reachesAlderStreet": any(comp_id[i] == c476 for i in alder_idxs),
            "reachesRowanRoad": any(comp_id[i] == c476 for i in rowan_idxs),
            "reachesWiderArterials": any(comp_id[i] == c476 for i in bedford_idxs),
        }

    disconnected_plan = []
    for i, r in enumerate(veh):
        if r.get("source") in ("developer_site_plan", "masterplan_2025") and comp_id[i] != main_comp:
            disconnected_plan.append({
                "id": r.get("id"),
                "name": r.get("name"),
                "sitePlanId": r.get("sitePlanId") or r.get("source"),
                "cls": r.get("cls"),
                "componentSize": comp_sizes[comp_id[i]],
            })

    return {
        "vehicularRoads": n,
        "componentCount": len(comp_sizes),
        "mainComponentSize": comp_sizes.get(main_comp, 0),
        "plot476Reachability": p476_reach,
        "disconnectedPlanRoads": disconnected_plan,
    }


def check_dev_greens(greens: list[dict], roads: list[dict], plots: list[dict]) -> dict:
    """Audit developer/site-plan greenspace polygons against vehicular roads, buildings, and each other."""
    dev_greens = [g for g in greens if g.get("source", "osm") != "osm" and len(g.get("pts", [])) >= 3]
    veh_roads = [r for r in roads if r.get("cls") in VEH and len(r.get("pts", [])) >= 2]

    crossed_by_roads: list[dict] = []
    containing_buildings: list[dict] = []
    overlapping_dev: list[dict] = []

    for gi, g in enumerate(dev_greens):
        gpts = g["pts"]
        gbb = rc.bbox_pts(gpts, 0.0)
        gname = g.get("name") or f"dev_green_{gi}"

        road_hits = []
        for ri, r in enumerate(veh_roads):
            rpts = r["pts"]
            if not rc.bboxes_overlap(gbb, rc.bbox_pts(rpts, 0.0)):
                continue
            inside_m = 0.0
            for k in range(len(rpts) - 1):
                a, b = rpts[k], rpts[k + 1]
                seg_len = math.hypot(b[0] - a[0], b[1] - a[1])
                steps = max(1, int(math.ceil(seg_len / 2.0)))
                for s in range(steps + 1):
                    t = s / steps
                    if rc.point_in_poly(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, gpts):
                        inside_m += seg_len / steps
            if inside_m >= 4.0:
                road_hits.append({
                    "road": r.get("id") or r.get("name") or f"osm_{ri}",
                    "source": r.get("source", "osm"),
                    "lengthInsideM": round(inside_m, 1),
                })
        if road_hits:
            crossed_by_roads.append({"name": gname, "sitePlanId": g.get("sitePlanId"), "roads": road_hits})

        b_hits = [
            p["id"] for p in plots
            if gbb[0] <= float(p["x"]) <= gbb[1] and gbb[2] <= float(p["z"]) <= gbb[3]
            and rc.point_in_poly(float(p["x"]), float(p["z"]), gpts)
        ]
        if b_hits:
            containing_buildings.append({"name": gname, "sitePlanId": g.get("sitePlanId"), "buildings": b_hits})

    for i in range(len(dev_greens)):
        g1 = dev_greens[i]
        bb1 = rc.bbox_pts(g1["pts"], 0.0)
        for j in range(i + 1, len(dev_greens)):
            g2 = dev_greens[j]
            if not rc.bboxes_overlap(bb1, rc.bbox_pts(g2["pts"], 0.0)):
                continue
            inter = rc.polygon_intersection_area(g1["pts"], g2["pts"])
            if inter > 20.0:
                overlapping_dev.append({
                    "a": g1.get("name") or f"dev_green_{i}",
                    "b": g2.get("name") or f"dev_green_{j}",
                    "areaM2": round(inter, 1),
                })

    return {
        "devGreenCount": len(dev_greens),
        "crossedByRoads": crossed_by_roads,
        "containingBuildings": containing_buildings,
        "overlappingDevGreens": overlapping_dev,
    }


def grade_alignments(inv: dict) -> list[dict]:
    """Grade each georeferenced sheet against the <=2 m RMSE, <=4 m max, >=3 check target."""
    grades = []
    for p in inv.get("plans", []):
        if p.get("coverageStatus") not in ("georeferenced_overlay", "georeferenced_partial"):
            continue
        al = p.get("alignment") or {}
        chk_rmse = al.get("independentCheckRmseM")
        chk_cnt = al.get("checkCount") or 0
        details = al.get("checkDetails") or []
        errors = [d.get("errM") for d in details]
        valid = (len(errors) == chk_cnt and all(
            type(e) in (int, float) and math.isfinite(e) and e >= 0 for e in errors
        ) and len({d.get("label") for d in details if d.get("label")}) == chk_cnt)
        max_chk = max(errors) if valid and errors else None
        if chk_rmse is not None and chk_cnt >= 3 and chk_rmse <= 2.0 and (max_chk is not None and max_chk <= 4.0):
            grade = "detailed_ok"
        elif chk_rmse is not None and chk_rmse <= 5.0 and chk_cnt >= 2:
            grade = "approximate_moderate"
        else:
            grade = "approximate"
        grades.append({
            "id": p["id"],
            "title": p["title"],
            "fitRmseM": al.get("rmseM"),
            "checkRmseM": chk_rmse,
            "maxCheckM": max_chk,
            "checkCount": chk_cnt,
            "grade": grade,
        })
    return grades


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wg = json.load(open(DATA / "willow-grove-plots.json", encoding="utf-8"))
    dp = json.load(open(DATA / "developer-plans.json", encoding="utf-8"))
    ctx = json.load(open(DATA / "town-context.json", encoding="utf-8"))
    inv = json.load(open(DATA / "site-plan-inventory.json", encoding="utf-8"))
    locked = json.load(open(REPO / "scripts" / "developer_plans_locked.json", encoding="utf-8"))

    all_plots = list(wg["plots"]) + list(dp["plots"])
    cw_hits, kb_hits = check_building_vs_roads(all_plots, ctx["roads"])
    zero_nudge = check_zero_nudge(dp["plots"])
    overlaps = check_building_overlaps(all_plots)
    graph = check_road_graph(ctx["roads"], wg["plots"])
    dev_greens = check_dev_greens(ctx.get("greens", []), ctx["roads"], all_plots)
    grades = grade_alignments(inv)

    cw_by_source = Counter(h["source"] for h in cw_hits)
    cw_by_parcel = Counter(h.get("parcel") or h.get("sitePlanId") or "unknown" for h in cw_hits)

    report = {
        "summary": {
            "totalPlots": len(all_plots),
            "willowGrovePlots": len(wg["plots"]),
            "developerPlanPlots": len(dp["plots"]),
            "totalRoads": len(ctx["roads"]),
            "carriagewayHits": len(cw_hits),
            "carriagewayHitsBySource": dict(cw_by_source),
            "kerbOnlyHits": len(kb_hits),
            "genuineBuildingOverlaps": overlaps["genuineOverlaps"],
            "sharedWallContacts": overlaps["sharedWallContacts"],
            "zeroNudgeChecked": zero_nudge["checkedCount"],
            "zeroNudgeDisplaced": len(zero_nudge["displacedOver2cm"]),
            "zeroNudgeMaxDeltaM": zero_nudge["maxDeltaM"],
            "droppedCrossPlanDuplicates": len(locked.get("droppedCrossPlanDuplicates", [])),
            "clippedOsmRoads": len(locked.get("roadClipAudit", [])),
            "disconnectedPlanRoads": len(graph["disconnectedPlanRoads"]),
            "plot476InMainComponent": graph["plot476Reachability"].get("inMainComponent", False),
            "devGreensCrossedByRoads": len(dev_greens["crossedByRoads"]),
            "devGreensContainingBuildings": len(dev_greens["containingBuildings"]),
            "overlappingDevGreens": len(dev_greens["overlappingDevGreens"]),
        },
        "carriagewayHitsByParcel": dict(sorted(cw_by_parcel.items())),
        "carriagewayHits": cw_hits,
        "kerbOnlyHits": kb_hits,
        "zeroNudge": zero_nudge,
        "buildingOverlaps": overlaps,
        "roadGraph": graph,
        "devGreens": dev_greens,
        "alignmentGrades": grades,
        "droppedCrossPlanDuplicates": locked.get("droppedCrossPlanDuplicates", []),
    }
    OUT_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    s = report["summary"]
    lines = [
        "# Wixams 3D — Geometry, Zero-Nudge & Road Connectivity QA Report",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
        f"| Total building/plot records | {s['totalPlots']} ({s['willowGrovePlots']} Barratt + {s['developerPlanPlots']} dev plans) |",
        f"| Total road polylines | {s['totalRoads']} |",
        f"| Carriageway collisions (>0.10 m, vertices + edges) | {s['carriagewayHits']} (dev/plan: {cw_by_source.get('developer_site_plan', 0) + cw_by_source.get('masterplan_2025', 0)}, osm: {cw_by_source.get('osm', 0)}) |",
        f"| Kerb-only overlaps (outside asphalt) | {s['kerbOnlyHits']} |",
        f"| Genuine building-vs-building overlaps | {s['genuineBuildingOverlaps']} |",
        f"| Shared-wall terrace contacts (<0.5 m² & <5%) | {s['sharedWallContacts']} |",
        f"| Zero-nudge max raw→output displacement | {s['zeroNudgeMaxDeltaM']:.4f} m ({s['zeroNudgeDisplaced']}/{s['zeroNudgeChecked']} >2 cm) |",
        f"| Cross-plan duplicates dropped (>35% area) | {s['droppedCrossPlanDuplicates']} |",
        f"| OSM roads corridor-clipped | {s['clippedOsmRoads']} |",
        f"| Road graph components / disconnected plan roads | {graph['componentCount']} / {s['disconnectedPlanRoads']} |",
        f"| Plot 476 reaches wider Wixams network | {s['plot476InMainComponent']} |",
        f"| Dev greens crossed by vehicular roads | {s['devGreensCrossedByRoads']} |",
        f"| Dev greens containing buildings | {s['devGreensContainingBuildings']} |",
        f"| Overlapping dev greens (>20 m²) | {s['overlappingDevGreens']} |",
        "",
        "## Carriageway Collisions by Parcel",
        "",
        "| Parcel / Plan | Count |",
        "| --- | ---: |",
    ]
    for k, v in sorted(cw_by_parcel.items()):
        lines.append(f"| `{k}` | {v} |")

    lines.extend([
        "",
        "## Alignment QA Grades (target: check RMSE ≤ 2.0 m, max ≤ 4.0 m, ≥ 3 checks)",
        "",
        "| Plan ID | Fit RMSE (m) | Check RMSE (m) | Max Check (m) | Checks | Grade |",
        "| --- | ---: | ---: | ---: | ---: | --- |",
    ])
    for g in grades:
        lines.append(
            f"| `{g['id']}` | {g['fitRmseM']} | {g['checkRmseM']} | {g['maxCheckM']} | {g['checkCount']} | `{g['grade']}` |"
        )

    lines.extend([
        "",
        "## Disconnected Plan Roads",
        "",
        "| Road ID | Name | Site Plan | Class | Comp Size |",
        "| --- | --- | --- | --- | ---: |",
    ])
    for r in graph["disconnectedPlanRoads"]:
        lines.append(f"| `{r['id']}` | {r['name'] or '—'} | `{r['sitePlanId']}` | `{r['cls']}` | {r['componentSize']} |")

    lines.append("")
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(
        f"Geometry QA: carriagewayHits={s['carriagewayHits']}, kerbOnly={s['kerbOnlyHits']}, "
        f"overlaps={s['genuineBuildingOverlaps']} (sharedWall={s['sharedWallContacts']}), "
        f"maxDelta={s['zeroNudgeMaxDeltaM']:.4f}m, disconnectedPlanRoads={s['disconnectedPlanRoads']}, "
        f"p476Connected={s['plot476InMainComponent']}"
    )


if __name__ == "__main__":
    main()
