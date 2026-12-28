#!/usr/bin/env python3
"""Regenerate data/index.csv and data/coverage.json from the lecture files.

data/index.csv is derived, never hand-edited. Every number in it comes out of
the 70 lecture files in data/, by the rules in scripts/datamodel.py, so the
stats screen and the lecture screens cannot disagree with the questions.

    python3 scripts/build_index.py            # rewrite both files
    python3 scripts/build_index.py --check     # fail if they are out of date
"""
import json
import sys

import datamodel as dm


def dump(obj):
    return json.dumps(obj, ensure_ascii=False)


def main(argv):
    check = "--check" in argv
    bank = dm.load()
    index = dm.build_index(bank)
    cov = dm.coverage(bank)
    counts = dm.counts(bank)
    cov_out = {
        "generated": "from data/*.csv by scripts/build_index.py",
        "counts": counts,
        "totals": cov["totals"],
        "excluded": cov["excluded"],
        "perLecture": cov["perLecture"],
        "missingExplanation": cov["missingExplanation"],
        "missingArabic": cov["missingArabic"],
    }

    stale = []
    for path, obj in ((dm.INDEX_PATH, index), (dm.COVERAGE_PATH, cov_out)):
        text = dump(obj)
        try:
            with open(path, encoding="utf-8") as fh:
                current = fh.read()
        except FileNotFoundError:
            current = None
        if current != text:
            stale.append(path)
            if not check:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text)

    if check:
        if stale:
            print("out of date: " + ", ".join(stale))
            print("run: python3 scripts/build_index.py")
            return 1
        print("index.csv and coverage.json match the lecture files")
        return 0

    print(f"index.csv: {index['total']} questions over {len(index['lectures'])} lectures, "
          f"{len(index['sets'])} sets, {len(index['byPaper'])} labels in byPaper")
    print(f"coverage.json: {counts['entries']} entries, {counts['unique']} unique, "
          f"{cov['totals']['withExplanation']} with an explanation, "
          f"{cov['totals']['withArabic']} with Arabic")
    print("rewritten: " + (", ".join(stale) if stale else "nothing (already current)"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
