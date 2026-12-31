#!/usr/bin/env python3
"""Name every built chunk after a hash of its own bytes, dependencies first.

The chunks carry a hash in the name, but it was written once by the bundler and never updated,
so editing a chunk left its URL unchanged: a browser with a warm HTTP cache served the old file
under the new build's number, and a fix could be live and invisible at the same time.

A chunk's content includes the names of the chunks it imports, so the names have to settle from
the leaves up: this walks the import graph in dependency order, rewrites each file's imports to
its dependencies' new names, and only then hashes it. One pass, no fixpoint needed.

Old files are kept, not renamed away - a student mid-session on the previous build must not have
the file pulled from under them. The mapping is appended to chunk-history.txt for pruning.

    python3 scripts/hash_chunks.py            # dry run
    python3 scripts/hash_chunks.py --apply
"""
import hashlib
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
APPLY = '--apply' in sys.argv
NAME = re.compile(r'^(?P<stem>.+)-(?P<hash>[A-Z0-9]{8})\.js$')
REF = re.compile(r'\./([A-Za-z0-9_.-]+\.js)')


def chunks():
    return sorted(f for f in os.listdir('.') if NAME.match(f) and os.path.isfile(f))


def order(files):
    deps = {}
    for f in files:
        deps[f] = {d for d in REF.findall(open(f, encoding='utf-8').read()) if d in files and d != f}
    seen, out = set(), []

    def visit(f, stack=()):
        if f in seen or f in stack:
            return
        for d in sorted(deps[f]):
            visit(d, stack + (f,))
        seen.add(f)
        out.append(f)
    for f in files:
        visit(f)
    return out, deps


def main():
    files = chunks()
    seq, deps = order(files)
    newname, newtext = {}, {}
    for f in seq:
        text = open(f, encoding='utf-8').read()
        for d in deps[f]:
            if d in newname:
                text = text.replace(d, newname[d])
        h = hashlib.sha256(text.encode('utf-8')).hexdigest().upper()[:8]
        newname[f] = '%s-%s.js' % (NAME.match(f).group('stem'), h)
        newtext[f] = text
    changed = {f: n for f, n in newname.items() if n != f}
    print('%d chunks, %d need a new name (dependency order)' % (len(files), len(changed)))
    for f in seq[:6]:
        if f in changed:
            print('  %s -> %s' % (f, changed[f]))
    if not APPLY:
        print('dry run; pass --apply to write')
        return
    for f in seq:
        open(newname[f], 'w', encoding='utf-8').write(newtext[f])
    # the entry points and the worker name chunks too
    for f in [x for x in os.listdir('.') if x.endswith(('.js', '.html', '.json')) and x not in files]:
        try:
            text = open(f, encoding='utf-8').read()
        except UnicodeDecodeError:
            continue
        new = text
        for old, nn in changed.items():
            new = new.replace(old, nn)
        if new != text:
            open(f, 'w', encoding='utf-8').write(new)
            print('  references updated in', f)
    open('chunk-history.txt', 'a', encoding='utf-8').write(
        ''.join('%s -> %s\n' % (o, n) for o, n in changed.items()))
    print('wrote %d chunks; old files kept' % len(changed))


if __name__ == '__main__':
    main()
