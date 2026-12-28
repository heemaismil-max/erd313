#!/usr/bin/env python3
"""One-off content repairs on the question bank, each one listed when it runs.

Nothing here invents a medical answer. It fixes spelling, cleans paper noise
out of prompts, normalises blanks, flags the four questions that are really
lecture notices, and marks the items whose figure carries the question. Every
change is printed with the question it touched, so the run can be read back.

    python3 scripts/fix_content.py --dry-run
    python3 scripts/fix_content.py
"""
import json
import re
import sys

import datamodel as dm

SPELLINGS = [
    (r"\bTriamcenolone\b", "Triamcinolone"),
    (r"\bWucheraria\b", "Wuchereria"),
    (r"\bAtheroscleeosis\b", "Atherosclerosis"),
    (r"\bAtype\b", "A type"),
    (r"\bHypothyroidis\b(?!m)", "Hypothyroidism"),
]

# "Encircle True or False: 11--" is a paper's instruction, not part of the statement.
ENCIRCLE = re.compile(r"^\s*encircle\s+(?:true|false)[^:]*:\s*\d+\s*[-–—]+\s*", re.I)

# The four questions that ask which material is required, or how much is examinable.
META = {"E38:1194", "E39:1195", "L10:1189", "R37:1193"}


def clean_prompt(text):
    s = text
    s = ENCIRCLE.sub("", s)
    s = re.sub(r"-{3,}|_{3,}", "______", s)
    s = re.sub(r"^\s*\d{1,2}\s+\d{1,2}\s+(?=[A-Za-z_])", "", s)
    return s.strip()


def main(argv):
    dry = "--dry-run" in argv
    bank = dm.load()
    changes = []

    for stem, q in dm.questions(bank):
        n = q.get("n")
        where = f"{stem}:{n}"

        prompt = q.get("prompt") or ""
        for pattern, replacement in SPELLINGS:
            if re.search(pattern, prompt):
                new = re.sub(pattern, replacement, prompt)
                if new != prompt:
                    changes.append(f"{where} spelling: {re.search(pattern, prompt).group(0)} -> {replacement}")
                    prompt = new
        for field in ("name", "ar", "term", "correction", "sourceNote", "alertText"):
            value = q.get(field)
            if isinstance(value, str):
                new = value
                for pattern, replacement in SPELLINGS:
                    new = re.sub(pattern, replacement, new)
                if new != value:
                    changes.append(f"{where} {field} spelling fixed")
                    q[field] = new
        cleaned = clean_prompt(prompt)
        if cleaned != (q.get("prompt") or ""):
            if cleaned != prompt:
                changes.append(f"{where} prompt cleaned: {prompt[:60]!r} -> {cleaned[:60]!r}")
            q["prompt"] = cleaned
        for field in ("details", "items", "papers"):
            value = q.get(field)
            if isinstance(value, list):
                fixed = [re.sub(pat, rep, v) if isinstance(v, str) else v for v in value for pat, rep in SPELLINGS] if False else value
                new_list = []
                for v in value:
                    if isinstance(v, str):
                        for pat, rep in SPELLINGS:
                            v = re.sub(pat, rep, v)
                    new_list.append(v)
                if new_list != value:
                    changes.append(f"{where} {field} spelling fixed")
                    q[field] = new_list
        options = q.get("o") or []
        for i, opt in enumerate(options):
            new = opt
            for pattern, replacement in SPELLINGS:
                new = re.sub(pattern, replacement, new)
            new = re.sub(r"-{3,}|_{3,}", "______", new)
            if new != opt:
                changes.append(f"{where} option {i} cleaned")
                options[i] = new

        if where in META:
            if not q.get("meta"):
                q["meta"] = True
                changes.append(f"{where} marked meta (lecture notice, out of the graded bank)")

        if q.get("incomplete") and not options and q.get("img"):
            prefix = "The figure below shows the question. "
            if not prompt.startswith(prefix.strip()):
                q["prompt"] = prefix + prompt
                changes.append(f"{where} image-only item: prompt now says the figure carries the question")

    if not dry:
        touched = sorted({c.split(":")[0] for c in changes})
        for stem in touched:
            with open(f"{dm.DATA}/{stem}.csv", "w", encoding="utf-8") as fh:
                fh.write(json.dumps(bank[stem], ensure_ascii=False))
    for line in changes:
        print("  " + line)
    print(f"{len(changes)} changes across {len({c.split(':')[0] for c in changes})} lecture files"
          + (" (dry run, nothing written)" if dry else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
