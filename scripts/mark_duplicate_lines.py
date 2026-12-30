#!/usr/bin/env python3
"""Mark the copies of a word-for-word repeated Arabic line, without rewriting any.

The owner's rule (25 Dec): a line that came back in a past-exam paper stays as it
is, and any other copy of it is marked "مكرر" with the questions it repeats from.
The app renders that note from the question's dupOf list, so marking is a data
change, not an edit to the Arabic.

For each group of identical "ar" lines:
  - a copy whose own label is a past-exam paper is left clean;
  - every other copy gains a dupOf entry for each other copy in the group,
    written "LEC:n" like the pointers provenance.py writes;
  - a group that is entirely past-exam lines is left alone.

    python3 scripts/mark_duplicate_lines.py            # report only
    python3 scripts/mark_duplicate_lines.py --apply    # write the lecture files
"""
import glob
import json
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
NOT_LECTURES = {"index", "slim", "slimtext", "slides"}
PAPER_WORDS = ("final", "mid", "summer", "past paper", "previous exams")


def is_paper(question):
    labels = [question.get("src") or ""] + list(question.get("papers") or [])
    for label in labels:
        low = (label or "").lower()
        if any(word in low for word in PAPER_WORDS):
            return True
    return False


def main(argv):
    apply = "--apply" in argv
    files = {}
    groups = defaultdict(list)
    for path in sorted(glob.glob(os.path.join(DATA, "*.csv"))):
        lid = os.path.basename(path)[:-4]
        if lid in NOT_LECTURES:
            continue
        with open(path, encoding="utf-8") as fh:
            files[lid] = json.load(fh)
        for q in files[lid].get("questions") or []:
            line = (q.get("ar") or "").strip()
            if line:
                groups[line].append((lid, q))

    marked = 0
    left_groups = 0
    left_copies = 0
    changed = set()
    for line, members in groups.items():
        if len(members) < 2:
            continue
        papers = [(lid, q) for lid, q in members if is_paper(q)]
        if len(papers) == len(members):
            left_groups += 1
            left_copies += len(members)
            continue
        for lid, q in members:
            if is_paper(q):
                continue
            links = [str(x) for x in (q.get("dupOf") or [])]
            added = False
            for other_lid, other in members:
                if other is q:
                    continue
                ref = f"{other_lid}:{other.get('n')}"
                if ref not in links:
                    links.append(ref)
                    added = True
            if added:
                q["dupOf"] = links
                changed.add(lid)
                marked += 1
    for lid in sorted(changed):
        if apply:
            with open(os.path.join(DATA, f"{lid}.csv"), "w", encoding="utf-8") as fh:
                json.dump(files[lid], fh, ensure_ascii=False, separators=(",", ":"))
    print(f"groups {sum(1 for m in groups.values() if len(m) > 1)} | "
          f"copies marked {marked} in {len(changed)} lectures | "
          f"groups left whole (all past-exam) {left_groups} holding {left_copies} copies | "
          f"{'written' if apply else 'dry run'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
