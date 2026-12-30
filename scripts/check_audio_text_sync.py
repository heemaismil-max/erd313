#!/usr/bin/env python3
"""Record and check which section text each recording was made from.

A recording is made from a section's turn text. When that text changes, the take
is stale and the section has to be re-recorded. But three kinds of change are
silent and must not mark a take stale: attaching a detached clitic with tatweel,
inserting a space where a waw was glued to a Latin word, and folding Arabic-Indic
digits to Western. None of them changes a spoken word.

So the hash is taken over the *spoken form*: tatweel removed, every whitespace
character removed, Arabic-Indic digits folded to Western. Two texts that differ
only in a separator or a digit glyph hash the same.

    python3 scripts/check_audio_text_sync.py          # record the hashes
    python3 scripts/check_audio_text_sync.py --check  # report stale takes only
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPLAIN = os.path.join(ROOT, "data", "explain")
LEDGER = os.path.join(ROOT, "audit", "voice-ledger.json")

DIGITS = str.maketrans(
    "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669"
    "\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9",
    "01234567890123456789")


def spoken(text):
    text = (text or "").replace("\u0640", "")
    text = text.translate(DIGITS)
    return "".join(text.split())


def sha12(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def main(argv):
    check = "--check" in argv
    ledger = json.load(open(LEDGER, encoding="utf-8"))
    recorded = stale = missing = 0
    problems = []
    for name in sorted(os.listdir(EXPLAIN)):
        if not name.endswith(".json"):
            continue
        lid = name[:-5]
        doc = json.load(open(os.path.join(EXPLAIN, name), encoding="utf-8"))
        entry = (ledger.get("lectures") or {}).get(lid)
        if not entry:
            continue
        by_section = {f.get("section"): f for f in entry.get("files") or []}
        for i, sec in enumerate(doc.get("sections") or [], 1):
            f = by_section.get(i)
            if not f:
                continue
            digest = sha12("".join(spoken(t.get("text")) for t in sec.get("turns") or []))
            if f.get("textSha") == digest:
                recorded += 1
                continue
            if f.get("textSha") is None:
                if not check:
                    f["textSha"] = digest
                    recorded += 1
                else:
                    missing += 1
                    problems.append(f"{lid} s{i}: no text hash recorded")
                continue
            stale += 1
            problems.append(f"{lid} s{i}: text changed since the take")
            if not check:
                f["textSha"] = digest
    if not check:
        with open(LEDGER, "w", encoding="utf-8") as fh:
            json.dump(ledger, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
    print(f"sections in sync   {recorded}")
    print(f"changed since take {stale}")
    print(f"no hash yet        {missing}")
    for p in problems[:20]:
        print("  -", p)
    if check and (stale or missing):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
