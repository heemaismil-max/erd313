#!/usr/bin/env python3
"""Point L02's primary slide array at the 43 deck pages, and empty the PowerPoint block.

Exact-match replacements only; every anchor is asserted before it is used.
Dry run unless --apply.
"""
import json, sys, re

ROOT = "/workspace/erd313"
APPLY = "--apply" in sys.argv
deck = json.load(open(f"{ROOT}/audit/l02-ppt-slides.json", encoding="utf-8"))
paths = [d["src"] for d in deck]
assert len(paths) == 43 and all(p.startswith("./assets/L02-pptx-") for p in paths), paths[:3]

# 1. chunk-3HXJ6VQA.js : primary array + catalogue pages
p1 = f"{ROOT}/chunk-3HXJ6VQA.js"
s1 = open(p1, encoding="utf-8").read()
old_arr = "L02:[z,ww,Uw,B,fw,_w,pw,a,Pw,cw,Aw]"
assert s1.count(old_arr) == 1, s1.count(old_arr)
new_arr = "L02:[" + ",".join(json.dumps(p) for p in paths) + "]"
old_cat = 'doctor:"Prof. Manal M. Shehata",pages:[1,11]'
assert s1.count(old_cat) == 1, s1.count(old_cat)
new_cat = 'doctor:"Prof. Manal M. Shehata",pages:[1,43]'
s1n = s1.replace(old_arr, new_arr).replace(old_cat, new_cat)
assert s1n != s1

# 2. Lecture-7Q2XKD4M.js : empty the L02 PowerPoint block array
p2 = f"{ROOT}/Lecture-7Q2XKD4M.js"
s2 = open(p2, encoding="utf-8").read()
start = s2.index("Ro={L02:[") + len("Ro={L02:")
end = s2.index("],L11:[", start) + 1
old_block = s2[start:end]
n_entries = len(re.findall(r"\{src:", old_block))
assert n_entries == 43, n_entries
assert old_block.startswith("[{src:") and old_block.endswith("]")
s2n = s2[:start] + "[]" + s2[end:]

print("chunk-3HXJ6VQA: primary array 11 -> 43 entries, catalogue pages [1,11] -> [1,43]")
print("Lecture chunk: L02 PowerPoint block", n_entries, "entries -> 0")
print("new primary array head:", new_arr[:120], "...")
if APPLY:
    open(p1, "w", encoding="utf-8").write(s1n)
    open(p2, "w", encoding="utf-8").write(s2n)
    print("written")
else:
    print("dry run, nothing written")
