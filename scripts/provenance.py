#!/usr/bin/env python3
"""Record where a repeated question appeared, without deleting a single entry.

The bank keeps every question it was compiled from, so a question that came
back in two past papers stays in both places. What it gains here is the link:
the first copy (the canonical one) carries "appearedIn" with the sets the other
copies came from, and each later copy carries "dupOf" with the canonical
question's number. Re-running is safe: it only writes when something changed.

    python3 scripts/provenance.py            # annotate the lecture files
    python3 scripts/provenance.py --check    # report only, exit 1 if incomplete
"""
import json
import sys

import datamodel as dm


def label_of(q):
    return dm.labels(q)


def annotate(bank):
    """Add appearedIn / dupOf. Returns {lecture: changed?} and a summary."""
    changed = set()
    same_lecture = dm.groups(bank, within_lecture_only=True)
    annotated = 0
    for (stem, _key), members in same_lecture.items():
        members = sorted(members, key=lambda pair: int(pair[1].get("n") or 0))
        canonical_lec, canonical = members[0]
        others = members[1:]
        own = set(label_of(canonical))
        appeared = []
        for _lec, q in others:
            for lab in label_of(q):
                if lab and lab not in own and lab not in appeared:
                    appeared.append(lab)
        if appeared:
            current = canonical.get("appearedIn") or []
            merged = appeared + [x for x in current if x not in appeared]
            if canonical.get("appearedIn") != merged:
                canonical["appearedIn"] = merged
                changed.add(canonical_lec)
                annotated += 1
        for _lec, q in others:
            links = [str(x) for x in (q.get("dupOf") or [])]
            # references are qualified with their lecture, so a student never sees a
            # bare number that does not exist in the lecture he is reading
            want = "%s:%s" % (stem, canonical.get("n"))
            if want not in links and str(canonical.get("n")) not in links:
                links.append(want)
                q["dupOf"] = links
                changed.add(stem)
                annotated += 1
    # Bank-wide repeats: a copy in another lecture is named with its lecture code,
    # so a student who meets the second copy can see where the first one lives.
    global_groups = dm.groups(bank)
    for (_scope, _key), members in global_groups.items():
        if len({stem for stem, _q in members}) < 2:
            continue
        for stem, q in members:
            extra = []
            for other_stem, other in members:
                if other is q:
                    continue
                labels = label_of(other)
                label = labels[0] if labels else ""
                entry = f"{other_stem} \xB7 {label}" if label else other_stem
                if other_stem == stem:
                    continue
                if entry not in extra:
                    extra.append(entry)
            if not extra:
                continue
            current = q.get("appearedIn") or []
            merged = current + [e for e in extra if e not in current]
            if merged != current:
                q["appearedIn"] = merged
                changed.add(stem)
                annotated += 1
    return changed, annotated, len(same_lecture)


def main(argv):
    check = "--check" in argv
    bank = dm.load()
    changed, annotated, groups = annotate(bank)
    if check:
        if changed:
            print(f"{annotated} questions still need provenance in {len(changed)} lectures: "
                  + ", ".join(sorted(changed)))
            return 1
        print(f"provenance complete: {groups} repeated-prompt groups in the same lecture, all linked")
        return 0
    for stem in sorted(changed):
        with open(f"{dm.DATA}/{stem}.csv", "w", encoding="utf-8") as fh:
            fh.write(json.dumps(bank[stem], ensure_ascii=False))
    print(f"{groups} repeated-prompt groups in the same lecture; "
          f"{annotated} questions annotated; {len(changed)} lecture files rewritten")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
