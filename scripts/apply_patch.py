#!/usr/bin/env python3
"""Apply a reviewer patch of the shape {lecture: {question number: {field: value}}}.

Prints what applied and what was skipped, per lecture, and never invents a
question: a number that is not in the file is reported, not created.
"""
import json, sys, os
import datamodel as dm

path = sys.argv[1]
patch = json.load(open(path, encoding="utf-8"))
bank = dm.load()
applied, skipped = [], []
touched = set()
for lec, items in patch.items():
    if lec not in bank:
        skipped.append((lec, "*", "lecture not in the bank"))
        continue
    qs = {q["n"]: q for q in bank[lec].get("questions") or []}
    for n, fields in items.items():
        q = qs.get(str(n))
        if q is None:
            skipped.append((lec, n, "question not in this lecture"))
            continue
        if not isinstance(fields, dict):
            skipped.append((lec, n, "payload is not a field map"))
            continue
        for k, v in fields.items():
            q[k] = v
        applied.append((lec, n, ",".join(sorted(fields))))
        touched.add(lec)
for lec in sorted(touched):
    with open(f"{dm.DATA}/{lec}.csv", "w", encoding="utf-8") as fh:
        fh.write(json.dumps(bank[lec], ensure_ascii=False))
print(f"applied {len(applied)} items over {len(touched)} lectures")
for a in applied[:5]:
    print("  ok", a)
if skipped:
    print(f"skipped {len(skipped)}:")
    for s in skipped:
        print("  skip", s)
