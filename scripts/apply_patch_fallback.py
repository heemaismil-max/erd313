#!/usr/bin/env python3
"""Apply a patch, and when a question is not in the lecture the patch names,
find it in the lecture it now lives in and apply it there."""
import json, sys
import datamodel as dm
patch = json.load(open(sys.argv[1], encoding="utf-8"))
bank = dm.load()
where = {}
for lec, d in bank.items():
    for q in d.get("questions") or []:
        where.setdefault(q["n"], []).append(lec)
applied, moved, skipped = [], [], []
touched = set()
for lec, items in patch.items():
    qs = {q["n"]: q for q in bank.get(lec, {}).get("questions") or []}
    for n, fields in items.items():
        target, home = None, lec
        if str(n) in qs:
            target = qs[str(n)]
        else:
            homes = [h for h in where.get(str(n), []) if h != lec]
            if len(homes) == 1:
                target = next(q for q in bank[homes[0]]["questions"] if q["n"] == str(n))
                home = homes[0]
                moved.append((lec, home, n))
        if target is None:
            skipped.append((lec, n, "not found anywhere" if not where.get(str(n)) else f"ambiguous: {where[str(n)]}"))
            continue
        for k, v in fields.items():
            target[k] = v
        applied.append((home, n))
        touched.add(home)
for lec in sorted(touched):
    with open(f"{dm.DATA}/{lec}.csv", "w", encoding="utf-8") as fh:
        fh.write(json.dumps(bank[lec], ensure_ascii=False))
print(f"applied {len(applied)} over {len(touched)} lectures; relocated {len(moved)}")
for m in moved[:12]:
    print("  moved", m)
if skipped:
    print(f"skipped {len(skipped)}:")
    for s in skipped:
        print("  skip", s)
