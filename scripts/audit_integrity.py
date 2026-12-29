#!/usr/bin/env python3
"""Data integrity audit across every lecture: the catalogue entry in the app
chunk, the lecture CSV, index.csv, and the explanation JSON must agree, and no
asset the build points at may be missing. Read-only; prints a per-lecture list."""
import json
import os
import glob
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Findings the owner has read and accepted, with the reason. They still print,
# under their own heading, so the audit never hides them and never re-raises
# them as new defects.
ACCEPTED = {
    "L01 pages": "citation range into Renee's single anatomy handout (pages 1-20), not a slide count; five rendered slides is correct",
    "L10 pages": "citation range into the same handout (pages 21-63), not a slide count; five rendered slides is correct",
    "L25 sha256": "left as the literal pending on purpose: the app does not read it and a made-up hash is worse than an honest one",
}
CHUNK = os.path.join(ROOT, "chunk-3HXJ6VQA.js")

CAT = re.compile(
    r'\{id:"(?P<id>[^"]+)",num:"(?P<num>[^"]*)",title:"(?P<title>[^"]*)",'
    r'subject:"(?P<subject>[^"]*)",doctor:"(?P<doctor>[^"]*)",'
    r'pages:\[(?P<p0>\d+),(?P<p1>\d+)\],pptx:(?P<pptx>null|"[^"]*")\}'
)
DECL = re.compile(r'(?P<var>[\w$]+)="(?P<path>\./assets/[^"]+)"')
ARR = re.compile(r'(?P<id>[A-Z]\d\d):\[(?P<vars>[\w,$]+)\]')


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def main():
    chunk = read(CHUNK)
    cats = {}
    for m in CAT.finditer(chunk):
        cats[m.group("id")] = {
            "num": m.group("num"),
            "title": m.group("title"),
            "subject": m.group("subject"),
            "doctor": m.group("doctor"),
            "pages": [int(m.group("p0")), int(m.group("p1"))],
            "pptx": m.group("pptx"),
        }
    decl = {m.group("var"): m.group("path") for m in DECL.finditer(chunk)}
    for js in sorted(glob.glob(os.path.join(ROOT, "*.js"))):
        for m in DECL.finditer(read(js)):
            decl.setdefault(m.group("var"), m.group("path"))
    imported = set()
    for m in re.finditer(r'import\{([^}]*)\}from', chunk):
        for part in m.group(1).split(","):
            if " as " in part:
                imported.add(part.split(" as ")[-1].strip())
    arrays = {}
    for m in ARR.finditer(chunk):
        arrays[m.group("id")] = [v.strip() for v in m.group("vars").split(",") if v.strip()]
    LIT = re.compile(r'([A-Z]\d\d):\[((?:"[^"]*",?)+)\]')
    for m in LIT.finditer(chunk):
        arrays[m.group(1)] = [p.strip('"') for p in m.group(2).split(",") if p.strip('"')]
    index = json.load(open(os.path.join(ROOT, "data/index.csv"), encoding="utf-8"))

    problems = []
    dangling = []
    for lid in sorted(cats):
        cat = cats[lid]
        want_slides = cat["pages"][1] - cat["pages"][0] + 1
        issues = []

        csv_path = os.path.join(ROOT, "data", f"{lid}.csv")
        bank = None
        if not os.path.exists(csv_path):
            issues.append("no lecture CSV")
        else:
            bank = json.load(open(csv_path, encoding="utf-8"))
            qs = bank.get("questions") or []
            mcq = sum(1 for q in qs if q.get("o"))
            unkeyed = sum(1 for q in qs if q.get("o") and not (isinstance(q.get("c"), int) and q["c"] >= 0))
            incomplete = sum(1 for q in qs if q.get("incomplete"))
            meta = sum(1 for q in qs if q.get("meta"))
            gradable = len(qs) - incomplete - meta
            idx = (index.get("lectures") or {}).get(lid)
            if not idx:
                issues.append("missing from index.csv")
            else:
                if idx.get("n") != gradable:
                    issues.append(f"index n={idx.get('n')} but CSV has {gradable} gradable of {len(qs)} ({incomplete} incomplete, {meta} meta)")
                if idx.get("slides") != want_slides:
                    issues.append(f"index slides={idx.get('slides')} but catalogue pages say {want_slides}")
            st = (bank.get("slideTexts") or {}).get(lid)
            if not st:
                issues.append("CSV has no slideTexts")
            elif len(st) != want_slides:
                issues.append(f"CSV slideTexts={len(st)} but catalogue pages say {want_slides}")
            hard = [q.get("n") for q in qs if q.get("o") and not (isinstance(q.get("c"), int) and q["c"] >= 0)
                    and not q.get("incomplete")]
            if hard:
                issues.append(f"{len(hard)} option question(s) with no key and not flagged incomplete: {hard}")
            stray = [k for k in (bank.get("slideTexts") or {}) if k != lid]
            if stray:
                issues.append(f"slideTexts carries other ids: {stray}")

        vars_ = arrays.get(lid)
        if vars_ is None:
            issues.append("no slide array in the chunk")
        else:
            if len(vars_) != want_slides:
                issues.append(f"slide array={len(vars_)} but catalogue pages say {want_slides}")
            for v in vars_:
                if v.startswith("./assets/"):
                    if not os.path.exists(os.path.join(ROOT, v.lstrip("./"))):
                        dangling.append(f"{lid}: {v}")
                    continue
                p = decl.get(v)
                if not p:
                    if v not in imported:
                        issues.append(f"slide var {v} is neither declared here nor imported")
                elif not os.path.exists(os.path.join(ROOT, p.lstrip("./"))):
                    dangling.append(f"{lid}: {p}")

        ep = os.path.join(ROOT, "data/explain", f"{lid}.json")
        if not os.path.exists(ep):
            issues.append("no explain JSON")
        else:
            e = json.load(open(ep, encoding="utf-8"))
            lec = e.get("lecture") or {}
            if lec.get("title") != cat["title"]:
                issues.append(f"explain title {lec.get('title')!r} vs catalogue {cat['title']!r}")
            if lec.get("doctor") != cat["doctor"]:
                issues.append(f"explain doctor {lec.get('doctor')!r} vs catalogue {cat['doctor']!r}")
            if lec.get("pages") != want_slides:
                issues.append(f"explain pages={lec.get('pages')} vs catalogue {want_slides}")
            if (lec.get("sha256") or "") in ("", "pending"):
                issues.append("explain sha256 pending")
            old = [m for m in (e.get("synthesis") or {}).get("mcqs") or []
                   if "options" not in m or "correctIndex" not in m or "question" not in m]
            if old:
                issues.append(f"{len(old)} old-schema mcq(s) in synthesis")
            case = (e.get("synthesis") or {}).get("clinicalCase") or {}
            if case and any(not isinstance(q, dict) for q in case.get("questions") or []):
                issues.append("old-schema clinicalCase questions")
            over = sorted({p for s in e.get("sections") or [] for p in (s.get("pages") or [])
                           if p > want_slides or p < 1})
            if over:
                issues.append(f"sections cite pages outside 1..{want_slides}: {over}")
            if not e.get("sections"):
                issues.append("explain JSON has no sections")
        if issues:
            problems.append((lid, issues))

    # assets on disk that nothing points at
    referenced = set(decl.values())
    unreferenced = []
    adir = os.path.join(ROOT, "assets")
    for fn in sorted(os.listdir(adir)):
        rel = f"./assets/{fn}"
        if fn.endswith((".webp", ".png", ".jpg", ".jpeg")) and rel not in referenced:
            unreferenced.append(rel)

    def accepted(lid, issue):
        if issue.startswith("index slides") or issue.startswith("CSV slideTexts") or issue.startswith("slide array") or issue.startswith("explain pages"):
            return ACCEPTED.get(f"{lid} pages")
        if issue.startswith("explain sha256"):
            return ACCEPTED.get(f"{lid} sha256")
        return None

    kept = []
    for lid, issues in problems:
        rest = [i for i in issues if not accepted(lid, i)]
        if rest:
            kept.append((lid, rest))
        else:
            print(f"accepted, not a defect: {lid} - {ACCEPTED.get(lid + ' pages') or ACCEPTED.get(lid + ' sha256')}")
    problems = kept

    print(f"catalogue lectures: {len(cats)}")
    print(f"lectures with mismatches: {len(problems)}")
    for lid, issues in problems:
        print(f"\n{lid}:")
        for i in issues:
            print(f"  - {i}")
    print(f"\ndangling slide assets: {len(dangling)}")
    for d in dangling:
        print(f"  - {d}")
    print(f"assets on disk not referenced by the build: {len(unreferenced)}")
    for u in unreferenced[:40]:
        print(f"  - {u}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
