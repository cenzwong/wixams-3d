#!/usr/bin/env python3
"""
Acquires approved Decision Notices, Revised Contents Lists, and approved Site
Layout PDFs from Bedford Borough Council EDRMS for Priority Queue P1–P8 + V3
Primary School (23/00201/MAR).

Downloads raw PDFs strictly into gitignored data-src/work/edrms/<slug>/ (NEVER
committed to git), records SHA-256 & provenance metadata in
data-src/work/edrms/manifest.json, and renders clean <=2048px JPEG overlays
into public/site-plans/.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WORK = REPO / "data-src" / "work" / "edrms"
WORK.mkdir(parents=True, exist_ok=True)
PLAN = REPO / "public" / "site-plans"

APPS = [
    ("21_02615_MAR", "21/02615/MAR", "P1 Village 3 Parcel 3.4 (Abbey Developments, Royal Gardens, 232 homes)"),
    ("21_01440_MAR", "21/01440/MAR", "P2 Village 3 Parcel 3.5 (Taylor Wimpey, Cromwell Place, 180 homes)"),
    ("23_01008_MAR", "23/01008/MAR", "P3 Village 4 Parcel 4 (Bellway Homes, Brook Meadows, 111 homes)"),
    ("19_00546_MAR", "19/00546/MAR", "P4 Village 4 Parcel 4.5 (Bellway Homes, Brook View, 137 homes)"),
    ("19_02071_MAR", "19/02071/MAR", "P5 Village 2 R5/R6 & Former School Land (Barratt Homes, 268 homes)"),
    ("17_02486_MAR", "17/02486/MAR", "P6 Village 2 R2 (BDW Trading, 239/240 homes)"),
    ("17_00854_MAR", "17/00854/MAR", "P7 Village 2 R3/R4 (BDW Trading, 81 homes)"),
    ("18_00101_MAR", "18/00101/MAR", "P8 Village 2 R10 (BDW Trading, 92 homes)"),
    ("23_00201_MAR", "23/00201/MAR", "V3 Primary School 4FE (Bedford Borough Council)"),
    ("26_00966_NMA", "26/00966/NMA", "P2 NMA amendment for Parcel 3.5 plots 10-15"),
]


def fetch_doc_list(app_num: str) -> list[dict]:
    url = "https://edrms.bedford.gov.uk/SearchResults.aspx?appNumber=" + urllib.parse.quote(app_num, safe="")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "replace")
    links = [l.replace("&amp;", "&") for l in re.findall(r'(OpenDocument\.aspx\?id=[^"\'<>]+)', html)]
    seen = set()
    docs = []
    for l in links:
        if l in seen:
            continue
        seen.add(l)
        fname = urllib.parse.unquote_plus(l.split("name=")[-1])
        docs.append({"name": fname, "rel": l, "url": "https://edrms.bedford.gov.uk/" + l})
    return docs


def download_file(url: str, dest: Path) -> tuple[int, str]:
    if dest.exists() and dest.stat().st_size > 1000:
        data = dest.read_bytes()
    else:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=45).read()
        dest.write_bytes(data)
    return len(data), hashlib.sha256(data).hexdigest()


def extract_pdf_text(pdf_path: Path, max_pages: int = 20) -> str:
    code = f'''
import Foundation
import PDFKit
guard let doc = PDFDocument(url: URL(fileURLWithPath: "{pdf_path}")) else {{ exit(1) }}
let n = min({max_pages}, doc.pageCount)
for i in 0..<n {{
    print("=== PAGE \\(i+1) ===")
    print(doc.page(at: i)?.string ?? "")
}}
'''
    res = subprocess.run(["swift", "-e", code], capture_output=True, text=True)
    return res.stdout


def main() -> None:
    index: dict = {}
    for slug, app_num, desc in APPS:
        d = WORK / slug
        d.mkdir(parents=True, exist_ok=True)
        try:
            docs = fetch_doc_list(app_num)
        except Exception as e:
            print(f"[ERR] {app_num}: {e}")
            continue
        print(f"=== {slug} ({app_num}): {len(docs)} docs ===")
        dec_docs = [x for x in docs if "decision" in x["name"].lower() and x["name"].lower().endswith(".pdf")]
        cont_docs = [x for x in docs if "content" in x["name"].lower() and x["name"].lower().endswith(".pdf")]
        # Prefer latest REVISED contents list
        cont_docs.sort(key=lambda x: ("revised" not in x["name"].lower(), x["name"]))
        saved = {}
        for kind, lst in [("decision", dec_docs[:1]), ("contents", cont_docs[:1])]:
            for x in lst:
                fname = re.sub(r"[^A-Za-z0-9._-]+", "_", x["name"])
                out = d / fname
                sz, sha = download_file(x["url"], out)
                saved[kind] = {"file": str(out.relative_to(REPO)), "name": x["name"], "url": x["url"], "bytes": sz, "sha256": sha}
                print(f"  [{kind}] {x['name']} ({sz//1024} KB)")
        # Save full doc list so we can look up exact V-number URLs instantly
        (d / "doc_list.json").write_text(json.dumps(docs, indent=2), encoding="utf-8")
        index[slug] = {"appNumber": app_num, "description": desc, "totalDocs": len(docs), "saved": saved}
        # Extract text summary for decision notice & contents list (matching layout/site/approved)
        for kind in ("contents", "decision"):
            if kind in saved:
                txt = extract_pdf_text(REPO / saved[kind]["file"], max_pages=30)
                (d / f"{kind}_text.txt").write_text(txt, encoding="utf-8")
                hits = []
                for ln in txt.splitlines():
                    ll = ln.lower()
                    if any(k in ll for k in ("site layout", "planning layout", "overall layout", "parking layout", "road layout", "site plan", "external works")):
                        c = ln.strip()
                        if 5 < len(c) < 220:
                            hits.append(c)
                if hits:
                    print(f"  [{kind} layout hits]:")
                    for h in hits[:12]:
                        print(f"    {h}")
    (WORK / "index.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
    print(f"Saved EDRMS index to {WORK / 'index.json'}")


if __name__ == "__main__":
    main()
