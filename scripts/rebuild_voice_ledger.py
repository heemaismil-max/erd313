#!/usr/bin/env python3
"""Rebuild audit/voice-ledger.json from the lecture JSONs.

The ledger is derived data: every section that carries an audio pointer gets a
row with the file, sha, duration, byte count and the hash of its spoken text.
Run it after any batch of takes so the published ledger matches what is live.

    python3 scripts/rebuild_voice_ledger.py
"""
import datetime
import glob
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPLAIN = os.path.join(ROOT, "data", "explain")
LEDGER = os.path.join(ROOT, "audit", "voice-ledger.json")

DIGITS = str.maketrans(
    "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669"
    "\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9",
    "01234567890123456789")


def text_sha(turns):
    spoken = "".join((t.get("text") or "").replace("\u0640", "").translate(DIGITS) for t in turns)
    return hashlib.sha256("".join(spoken.split()).encode("utf-8")).hexdigest()[:12]


def main():
    old = {}
    if os.path.exists(LEDGER):
        old = json.load(open(LEDGER, encoding="utf-8"))
    out = {"updated": datetime.datetime.now().astimezone().replace(microsecond=0).isoformat(),
           "note": old.get("note", ""), "lectures": {}}
    sections = 0
    for path in sorted(glob.glob(os.path.join(EXPLAIN, "*.json"))):
        lid = os.path.basename(path)[:-5]
        doc = json.load(open(path, encoding="utf-8"))
        files = []
        for i, sec in enumerate(doc.get("sections") or [], 1):
            audio = sec.get("audio")
            if not audio:
                continue
            files.append({"section": i,
                          "file": audio.get("file"),
                          "sha": audio.get("sha"),
                          "durationSeconds": audio.get("durationSeconds"),
                          "bytes": audio.get("bytes"),
                          "textSha": text_sha(sec.get("turns") or [])})
        if not files:
            continue
        sections += len(files)
        out["lectures"][lid] = {"voice": "gemini",
                                "sections": [f["section"] for f in files],
                                "stale": [],
                                "files": files}
    with open(LEDGER, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print(f"lectures {len(out['lectures'])} sections {sections} updated {out['updated']}")


if __name__ == "__main__":
    main()
