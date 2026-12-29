#!/usr/bin/env python3
"""Stamp audio.sha on every lecture recording pointer.

The player asks for a recording as data/explain/audio/<file>?h=<key>. The key is
read from the lecture JSON: audio.sha first, then audio.bytes, then the duration.
Only the sha changes when a recording is re-recorded, so a new take is a new URL
and a stored copy of the old one can never be served under the new text.

    python3 scripts/stamp_audio_sha.py          # stamp, report what changed
    python3 scripts/stamp_audio_sha.py --check  # report only, exit 1 if any is stale

The file keeps its name. The sha is the first 12 hex characters of the mp3's
sha256, which is what the other tree uses, so the two agree.
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPLAIN = os.path.join(ROOT, "data", "explain")
AUDIO = os.path.join(EXPLAIN, "audio")

BLOCK = re.compile(r'("audio":\s*\{\s*\n)(\s*)("file":\s*"([^"]+)")')


def sha12(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:12]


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

        def repl(m):
            nonlocal stamped, stale, missing
            head, indent, fileline, filename = m.group(1), m.group(2), m.group(3), m.group(4)
            src = os.path.join(AUDIO, filename)
            if not os.path.isfile(src):
                missing += 1
                problems.append(f"{name}: audio file {filename} is not there")
                return m.group(0)
            digest = sha12(src)
            stamped += 1
            rest = text[m.end():]
            have = re.match(r',\s*\n\s*"sha":\s*"([^"]*)"', rest)
            if have and have.group(1) == digest:
                return m.group(0)
            stale += 1
            if check:
                return m.group(0)
            if have:
                return m.group(0) + ''
            return head + indent + fileline + ",\n" + indent + '"sha": "' + digest + '"'

        new = BLOCK.sub(repl, text)

        # an existing sha line that no longer matches is rewritten in place
        if not check:
            for m in BLOCK.finditer(new):
                filename = m.group(4)
                src = os.path.join(AUDIO, filename)
                if not os.path.isfile(src):
                    continue
                digest = sha12(src)
                tail = new[m.end():]
                hm = re.match(r',\s*\n(\s*)"sha":\s*"([^"]*)"', tail)
                if hm and hm.group(2) != digest:
                    start = m.end() + hm.start(2)
                    end = m.end() + hm.end(2)
                    new = new[:start] + digest + new[end:]

        if new != text:
            changed_files += 1
            if not check:
                json.loads(new)  # refuse to write something that does not parse
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(new)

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
