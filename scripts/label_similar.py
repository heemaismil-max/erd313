#!/usr/bin/env python3
"""Mark similar questions (سؤال مشابه) from the reviewer's paraphrase clusters.

The reviewer's file (review/r1-duplicate-clusters.csv) clusters questions that
are about the same point. Most of those clusters do NOT hold the same question:
the prompts differ after the bank's normalisation, and in some of them the
answer key differs too. They must not be labelled مكرر, which says "this is the
same question again". They get their own field instead:

    simOf: ["LECTURE:number"]   the cluster's oldest question

dupOf is untouched: it stays the label for a textual repeat, and this script
never writes or clears it. A question can carry both.

    python3 scripts/label_similar.py            # label, report counts
    python3 scripts/label_similar.py --check    # report only, exit 1 if anything is unlabelled
"""
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
CLUSTERS = os.path.join(ROOT, "review", "r1-duplicate-clusters.csv")


def norm(text):
    return re.sub(r"[^a-z0-9\u0600-\u06ff]+", " ", str(text or "").lower()).strip()


def load_bank():
    bank = {}
    files = {}
    for name in sorted(os.listdir(DATA)):
        if not name.endswith(".csv"):
            continue
        with open(os.path.join(DATA, name), encoding="utf-8") as fh:
            obj = json.load(fh)
        if not isinstance(obj, dict):
            continue
        files[name[:-4]] = obj
        for q in obj.get("questions", []):
            if isinstance(q, dict):
                bank[(q.get("p") or name[:-4], str(q.get("n")))] = q
    return bank, files


def main(argv):
    check = "--check" in argv
    bank, files = load_bank()

    clusters = {}
    status = {}
    with open(CLUSTERS, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            clusters.setdefault(row["cluster"], []).append(row)
            status[row["cluster"]] = row["status"]

    paraphrase = textual = 0
    labelled = 0
    already = 0
    touched = set()
    keys_differ = 0
    missing = 0
    skipped_marked = 0
    for cid, rows in clusters.items():
        if status.get(cid) != "UNMARKED":
            # already marked, or a paper-only cluster the reviewer says to leave
            skipped_marked += 1
            continue
        members = []
        for row in rows:
            q = bank.get((row["lecture"], row["n"]))
            if q is None:
                missing += 1
                continue
            members.append((row["lecture"], row["n"], q))
        if len(members) < 2:
            continue
        if len({norm(q.get("prompt")) for _, _, q in members}) == 1:
            textual += 1
            continue
        paraphrase += 1
        if len({q.get("c") for _, _, q in members}) > 1:
            keys_differ += 1
        members.sort(key=lambda m: (int(m[1]) if m[1].isdigit() else 10 ** 9, m[0]))
        stem0, n0, canon = members[0]
        ref = f"{canon.get('p') or stem0}:{n0}"
        for stem, n, q in members[1:]:
            if q.get("simOf"):
                already += 1
                continue
            q["simOf"] = [ref]
            labelled += 1
            touched.add(stem)

    if not check:
        for stem in sorted(touched):
            path = os.path.join(DATA, f"{stem}.csv")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(json.dumps(files[stem], ensure_ascii=False))

    print(f"clusters in file      {len(clusters)}")
    print(f"textual (dupOf)       {textual}")
    print(f"paraphrase clusters   {paraphrase}")
    print(f"  of those key differs {keys_differ}")
    print(f"newly labelled simOf  {labelled}")
    print(f"already labelled      {already}")
    print(f"rows missing in bank  {missing}")
    print(f"clusters skipped      {skipped_marked} (already marked or paper-only)")
    print(f"files touched         {len(touched)}")
    if check and labelled:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
