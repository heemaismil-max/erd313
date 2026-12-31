#!/usr/bin/env python3
"""Re-apply build 691's edits to whatever tree is in the repo right now.

The site ships as built files with content-hashed chunk names, so a build from
another agent renames every chunk: the patch scripts in this directory name
files that will not exist any more. This wrapper finds each file by a line of its
content instead of by name, runs the five patch scripts in order, and stops at
the first one that cannot find what it expects.

    python3 scripts/reapply_691.py --resolve-only   # show what it would patch
    python3 scripts/reapply_691.py                  # apply all five
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

# Each role: the names it has had, and lines of content that identify it. A
# signature must survive another agent's edits, so it is a line the site shows or
# a declaration shape, never a hash.
ROLES = {
    'lecture': (['Lecture-8B0B9A6A.js'], [
        'The questions for this lecture are still being written.',
        'The cards for this lecture are still being written.',
        'className:"quiz-part"',
    ]),
    'paper': (['Paper-CEF45BA4.js'], [
        'function ae({store:O,go:F,title:w,subtitle:$',
        'children:"Run it again"',
    ]),
    'citation': (['chunk-C97B6622.js'], [
        'function __slideBody(text)',
        'Slide retrieval: BM25 over the lecture',
    ]),
    'store': (['chunk-B7276189.js'], [
        'function H(e){if(!e||typeof e!="object")return U;',
        'erd313.srs.',
    ]),
    'defaults': (['chunk-DF06658E.js'], [
        'function ne(){return{track:{},answers:{},reviews:{}',
        'drillHour:20,written:{}',
    ]),
}

SCRIPTS = ['patch_691.py', 'patch_691_worker.py', 'patch_691_check.py',
           'patch_691_flow.py', 'patch_691_cards.py', 'patch_691_route.py']


REF = re.compile(r'"\./([A-Za-z0-9._-]+\.js)"')


def live_graph(entry='main.js'):
    """Only the files this build actually loads: every other chunk is an old copy."""
    seen, queue = [], [entry]
    while queue:
        name = queue.pop(0)
        if name in seen or not os.path.exists(name):
            continue
        seen.append(name)
        try:
            text = open(name, encoding='utf-8').read()
        except UnicodeDecodeError:
            continue
        for found in REF.findall(text):
            if found not in seen:
                queue.append(found)
    return [n for n in seen if n != entry]


def candidates():
    return live_graph()


def resolve():
    files = candidates()
    found = {}
    for role, (names, sigs) in ROLES.items():
        hits = []
        for name in files:
            try:
                text = open(name, encoding='utf-8').read()
            except (UnicodeDecodeError, OSError):
                continue
            score = sum(1 for s in sigs if s in text)
            if score:
                hits.append((score, name))
        hits.sort(reverse=True)
        if not hits or hits[0][0] < 2:
            raise SystemExit(f'{role}: no file carries two of its signatures ({hits[:3]})')
        found[role] = hits[0][1]
        if len(hits) > 1 and hits[1][0] == hits[0][0]:
            # Identical copies of a chunk from an older build sit in the tree beside the
            # live one. The entry bundle names the live one; the old copy is only
            # referenced by other old copies.
            entry = open('main.js', encoding='utf-8').read()
            tied = [n for (sc, n) in hits if sc == hits[0][0] and n in entry]
            if len(tied) == 1:
                found[role] = tied[0]
                continue
            raise SystemExit(f'{role}: ambiguous between {hits[0][1]} and {hits[1][1]}')
    return found


def main():
    only = '--resolve-only' in sys.argv
    found = resolve()
    for role, name in found.items():
        print(f'  {role:9s} -> {name}')
    if only:
        return 0
    renames = {
        'Lecture-8B0B9A6A.js': found['lecture'],
        'Paper-CEF45BA4.js': found['paper'],
        'chunk-C97B6622.js': found['citation'],
        'chunk-B7276189.js': found['store'],
        'chunk-DF06658E.js': found['defaults'],
    }
    for script in SCRIPTS:
        src = open(os.path.join('scripts', script), encoding='utf-8').read()
        for old, new in renames.items():
            src = src.replace(old, new)
        tmp = os.path.join('scripts', '.tmp_' + script)
        open(tmp, 'w', encoding='utf-8').write(src)
        try:
            print(f'== {script}')
            r = subprocess.run([sys.executable, tmp], cwd=ROOT)
            if r.returncode:
                raise SystemExit(f'{script} failed; tree left as it is up to that point')
        finally:
            os.remove(tmp)
    print('all five applied')
    return 0


if __name__ == '__main__':
    sys.exit(main())
