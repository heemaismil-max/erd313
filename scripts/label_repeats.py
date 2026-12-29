#!/usr/bin/env python3
"""Mark every repeat that has no label yet.

A repeat is a question whose prompt matches another question's prompt after the
bank's own normalisation (scripts/datamodel.py, groups()). The first occurrence
in (lecture, number) order is the original; every later one is the repeat, and
the app shows "مكرر · repeats <ref>" on it when it carries dupOf. This script
fills dupOf for the repeats that have none, pointing at the original, using the
qualified form LECTURE:number the rest of the bank uses.

    python3 scripts/label_repeats.py            # label, report counts
    python3 scripts/label_repeats.py --check    # report only, exit 1 if any lack a label

Questions already carrying dupOf are left exactly as they are: those were
chosen by hand and point at the paper the repeat came from.
"""
import json
import os
import sys

import datamodel as dm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")


def sort_key(item):
    """Oldest question number first: it is the occurrence that entered the bank first."""
    stem, q = item
    n = q.get("n")
    return (int(n) if str(n).isdigit() else 10 ** 9, stem)


def main(argv):
    check = "--check" in argv
    bank = dm.load()
    groups = dm.groups(bank)

    added = 0
    already = 0
    touched = set()
    plan = []
    for key, members in groups.items():
        ordered = sorted(members, key=sort_key)
        stem, canon = ordered[0]
        ref = f"{canon.get('p') or stem}:{canon.get('n')}"
        for stem2, q in ordered[1:]:
            if q.get("dupOf"):
                already += 1
                continue
            plan.append((stem2, q.get("n"), ref))
            q["dupOf"] = [ref]
            added += 1
            touched.add(stem2)

    if not check:
        for stem in sorted(touched):
            path = os.path.join(DATA, f"{stem}.csv")
            # write the objects we just labelled, not a fresh read of the file
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(json.dumps(bank[stem], ensure_ascii=False))

    print(f"repeat groups        {len(groups)}")
    print(f"already labelled     {already}")
    print(f"newly labelled       {added}")
    print(f"files touched        {len(touched)}")
    for stem, n, ref in plan[:10]:
        print(f"  {stem}:{n} -> {ref}")
    if check and added:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
