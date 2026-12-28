#!/usr/bin/env python3
"""Give every written question the same shape: no options, no key.

The bank mixed two spellings for "there is nothing to grade here": some written
questions carried "c": 0 and five carried "c": 1, which reads like a key that
points at nothing. The app already treats an empty option list as written and
asks the student to mark it, so the only safe value is -1.

    python3 scripts/normalize_written.py
    python3 scripts/normalize_written.py --check
"""
import json
import sys

import datamodel as dm


def main(argv):
    check = "--check" in argv
    bank = dm.load()
    fixed = []
    for stem, q in dm.questions(bank):
        if (q.get("o") or []) == [] and q.get("c") != -1:
            fixed.append((stem, q))
            if not check:
                q["c"] = -1
    if check:
        if fixed:
            print(f"{len(fixed)} written questions still carry a key: "
                  + ", ".join(f"{s}:{q['n']} (c={q['c']})" for s, q in fixed[:20]))
            return 1
        print("every written question has c = -1")
        return 0
    touched = sorted({s for s, _ in fixed})
    for stem in touched:
        with open(f"{dm.DATA}/{stem}.csv", "w", encoding="utf-8") as fh:
            fh.write(json.dumps(bank[stem], ensure_ascii=False))
    for s, q in fixed:
        print(f"  {s}:{q['n']} written, c -> -1")
    print(f"{len(fixed)} written questions normalised in {len(touched)} lecture files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
