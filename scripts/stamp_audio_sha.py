#!/usr/bin/env python3
"""Stamp audio.sha and audio.bytes on every lecture recording pointer.

The player asks for a recording as data/explain/audio/<file>?h=<key>. The key is
read from the lecture JSON: audio.sha first, then audio.bytes, then the duration.
Only the sha changes when a recording is re-recorded, so a new take is a new URL
and a stored copy of the old one can never be served under the new text.

    python3 scripts/stamp_audio_sha.py          # stamp, report what changed
    python3 scripts/stamp_audio_sha.py --check  # report only, exit 1 if any is stale

The file keeps its name. The sha is the first 12 hex characters of the mp3's
sha256, which is what the other tree uses, so the two agree.

This works on parsed JSON, not on the file's text. The earlier version matched a
pretty-printed pattern with a regular expression and reported "files changed 0"
on a lecture JSON written on one line, which is how L20 was written: it found
nothing to check and said so as success. Parsing the object means the shape of
the file cannot hide a stale stamp.
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPLAIN = os.path.join(ROOT, "data", "explain")
AUDIO = os.path.join(EXPLAIN, "audio")


def sha12(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:12]


def sections_of(doc):
    """Every object in the file that carries an audio pointer, sections first."""
    out = []
    for key in ("sections",):
        for sec in doc.get(key) or []:
            if isinstance(sec, dict) and isinstance(sec.get("audio"), dict):
                out.append(sec["audio"])
    audio = doc.get("audio")
    if isinstance(audio, dict):
        out.append(audio)
    return out


def main(argv):
    check = "--check" in argv
    stamped = stale = missing = 0
    changed_files = 0
    problems = []

    for name in sorted(os.listdir(EXPLAIN)):
        if not name.endswith(".json"):
            continue
        path = os.path.join(EXPLAIN, name)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        try:
            doc = json.loads(text)
        except Exception as exc:
            problems.append(f"{name}: does not parse ({exc})")
            continue
        pretty = text.lstrip().startswith("{\n")

        touched = False
        for audio in sections_of(doc):
            filename = audio.get("file")
            if not isinstance(filename, str) or not filename.strip():
                continue
            src = os.path.join(AUDIO, filename.strip())
            if not os.path.isfile(src):
                missing += 1
                problems.append(f"{name}: audio file {filename} is not there")
                continue
            stamped += 1
            digest = sha12(src)
            size = os.path.getsize(src)
            if audio.get("sha") != digest or audio.get("bytes") != size:
                stale += 1
                if not check:
                    audio["sha"] = digest
                    audio["bytes"] = size
                    touched = True

        if touched and not check:
            changed_files += 1
            if pretty:
                body = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
            else:
                body = json.dumps(doc, ensure_ascii=False, separators=(",", ":"))
            json.loads(body)  # refuse to write something that does not parse
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)

    print(f"audio pointers   {stamped}")
    print(f"missing files    {missing}")
    print(f"stale or absent  {stale}")
    print(f"files changed    {changed_files}")
    for p in problems[:20]:
        print(f"  - {p}")
    if check and (stale or missing):
        return 1
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
