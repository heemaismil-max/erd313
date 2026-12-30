#!/usr/bin/env python3
"""Derive every lecture's per-page coverage from its own sections.

The page list used to be maintained beside the sections, so it could disagree
with them: a page could be listed as explained with no section claiming it, or
list the wrong section titles. This regenerates it from the sections instead.

Rules, one per page 1..N where N is the lecture's slide count:

  explained  at least one section lists the page in its own "pages" array;
             sectionTitles are those sections' titles, in section order.
  closing    no section claims it and the deck page carries no text (a thank-you
             or divider slide). Nothing to explain, so it is not counted as
             missing.
  missing    no section claims it and the deck page does carry text.

Counters are counted from the data, not stored beside it: explained and missing
from the page list, warned as the number of distinct pages that carry a warning
in the lecture's own warnings array. Everything else in the coverage object is
left alone.

    python3 scripts/build_coverage_pages.py            # report only
    python3 scripts/build_coverage_pages.py --apply    # write the lectures
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPLAIN = os.path.join(ROOT, "data", "explain")
SLIDES = os.path.join(ROOT, "data", "slides.csv")
L02_DECK = os.path.join(ROOT, "audit", "l02-ppt-slides.json")


def deck_text():
    """page text per lecture, as far as the sources carry it."""
    out = {}
    try:
        with open(SLIDES, encoding="utf-8") as fh:
            for s in json.load(fh).get("slides") or []:
                out.setdefault(s.get("l"), {})[int(s.get("n"))] = s.get("t") or ""
    except FileNotFoundError:
        pass
    if os.path.exists(L02_DECK):
        with open(L02_DECK, encoding="utf-8") as fh:
            deck = json.load(fh)
        out["L02"] = {int(s["n"]): s.get("text") or "" for s in deck}
    return out


def derive(doc, texts):
    sections = doc.get("sections") or []
    cov = doc.get("coverage") or {}
    old_pages = cov.get("pages") or []
    count = max([p.get("page") or 0 for p in old_pages] or [0])
    if not count:
        count = max([pg for s in sections for pg in (s.get("pages") or [])] or [0])
    pages = []
    for n in range(1, count + 1):
        holders = [s.get("title") for s in sections if n in (s.get("pages") or [])]
        if holders:
            status = "explained"
        elif not (texts.get(n) or "").strip():
            status = "closing"
        else:
            status = "missing"
        pages.append({"page": n, "status": status, "sectionTitles": holders})
    new = dict(cov)
    new["pages"] = pages
    new["explained"] = sum(1 for p in pages if p["status"] == "explained")
    new["missing"] = sum(1 for p in pages if p["status"] == "missing")
    new["warned"] = len({w.get("page") for w in doc.get("warnings") or []})
    return new


def main(argv):
    apply = "--apply" in argv
    texts = deck_text()
    changed = []
    for path in sorted(glob.glob(os.path.join(EXPLAIN, "*.json"))):
        lid = os.path.basename(path)[:-5]
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        before = doc.get("coverage") or {}
        after = derive(doc, texts.get(lid) or {})
        if before == after:
            continue
        changed.append(lid)
        diff = []
        old_by = {p["page"]: p for p in before.get("pages") or []}
        for p in after["pages"]:
            o = old_by.get(p["page"])
            if not o or o.get("status") != p["status"] or sorted(o.get("sectionTitles") or []) != sorted(p["sectionTitles"]):
                diff.append(f"p{p['page']} {o and o.get('status')}/{len(o.get('sectionTitles') or []) if o else '-'}"
                            f" -> {p['status']}/{len(p['sectionTitles'])}")
        print(f"{lid}: " + ", ".join(diff[:6]) + (" ..." if len(diff) > 6 else ""))
        if apply:
            doc["coverage"] = after
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(doc, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(changed)} lecture(s) {'rewritten' if apply else 'would change'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
