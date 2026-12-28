#!/usr/bin/env python3
"""Re-apply this night's decided fixes on top of an incoming data drop.

The drop replaces whole lecture files, so the fixes logged in /tmp/night_log*.json
are re-applied by id. Idempotent: setting a field to the value it already holds is
a no-op. Prints every place the drop disagreed with a decided fix.
"""
import json, glob, os, sys

DATA = 'data'
SKIP = {'index', 'slim', 'slimtext'}
files = {}
for f in sorted(glob.glob(os.path.join(DATA, '*.csv'))):
    stem = os.path.basename(f)[:-4]
    if stem not in SKIP:
        files[stem] = json.load(open(f, encoding='utf-8'))

def locate(qid):
    s, n = qid.split(':')
    for stem, obj in files.items():
        for q in obj['questions']:
            if q['n'] == n:
                return stem, q
    return None, None

log = []
for p in ('/tmp/night_log.json', '/tmp/night_log2.json'):
    if os.path.exists(p):
        d = json.load(open(p, encoding='utf-8'))
        log += d['patches'] if isinstance(d, dict) else d

conflicts, applied, missing = [], 0, []
for e in log:
    qid = e['id']
    stem, q = locate(qid)
    if q is None:
        missing.append(qid); continue
    if 'file' in e.get('after', {}) and 'file' in e.get('before', {}):
        dest = e['after']['file']
        if stem != dest:
            files[stem]['questions'].remove(q)
            q['p'] = dest
            files[dest]['questions'].append(q)
            applied += 1
        continue
    for k, v in e['after'].items():
        cur = q.get(k, '<absent>')
        if cur != v:
            if cur != e['before'].get(k):
                conflicts.append((qid, k, str(cur)[:90], str(v)[:90]))
            if v is None:
                q.pop(k, None)
            else:
                q[k] = v
            applied += 1

for stem, obj in files.items():
    p = os.path.join(DATA, stem + '.csv')
    raw = open(p, encoding='utf-8').read()
    new = json.dumps(obj, ensure_ascii=False) + ('\n' if raw.endswith('\n') else '')
    if new != raw:
        open(p, 'w', encoding='utf-8').write(new)

print('re-applied field writes:', applied)
print('ids not found:', missing)
print('places the drop disagreed with a decided fix:', len(conflicts))
for c in conflicts:
    print('  ', c[0], c[1], '| drop:', c[2], '| decided:', c[3])
