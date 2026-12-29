#!/usr/bin/env python3
"""Regenerate data/slimtext.csv from the lecture files.

slimtext.csv is the light index the app reads first: one row per question with
its number, prompt and Arabic line. It used to be maintained by hand beside the
data, which is how it drifts. This writes it from the lecture CSVs instead.

    python3 scripts/build_slimtext.py           # rewrite
    python3 scripts/build_slimtext.py --check   # exit 1 if it is out of date
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SKIP = {"index", "slim", "slimtext", "slides", "coverage"}


def rows():
    out = []
    for name in sorted(os.listdir(DATA)):
        if not name.endswith(".csv") or name[:-4] in SKIP:
            continue
        with open(os.path.join(DATA, name), encoding="utf-8") as fh:
            try:
                blob = json.load(fh)
            except ValueError:
                continue
        qs = blob.get("questions", blob) if isinstance(blob, dict) else blob
        for q in qs:
            if not isinstance(q, dict) or q.get("n") is None:
                continue
            out.append({"n": str(q.get("n")), "prompt": q.get("prompt") or "",
                        "ar": q.get("ar") or ""})
    out.sort(key=lambda r: int(r["n"]))
    return out


def main(argv):
    want = rows()
    path = os.path.join(DATA, "slimtext.csv")
    have = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            have = json.load(fh)
    if "--check" in argv:
        if len(have) != len(want) or any((a.get("ar") or "") != (b.get("ar") or "") or
                                        (a.get("prompt") or "") != (b.get("prompt") or "")
                                        for a, b in zip(have, want)):
            print("slimtext.csv is out of date (run scripts/build_slimtext.py)")
            return 1
        print(f"slimtext.csv matches the lecture files ({len(want)} rows)")
        return 0
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(want, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"slimtext.csv: {len(want)} rows written")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
