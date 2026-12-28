#!/usr/bin/env python3
"""Field-level merge of an incoming answers patch (NIGHT-LEDGER.md).

The patch's pre-image is the clone (3f1e473); this working copy has moved on, so a
whole-file apply would undo decided fixes. Every field is merged three ways: where
this copy still holds the pre-image value the patch's value is taken; where this
copy changed it, this copy wins and the collision is logged.
"""
import json, glob, os
BASE = '/tmp/base/data'        # pre-image with the patch applied
PRISTINE = '/tmp/base0/data'   # pre-image, untouched
MINE = 'data'
SKIP = {'index', 'slim', 'slimtext', 'slides'}
taken = kept = 0
conflicts = []
for f in sorted(glob.glob(os.path.join(MINE, '*.csv'))):
    name = os.path.basename(f)
    stem = name[:-4]
    if stem in SKIP:
        continue
    bp, pp = os.path.join(BASE, name), os.path.join(PRISTINE, name)
    if not (os.path.exists(bp) and os.path.exists(pp)):
        continue
    theirs = {q['n']: q for q in json.load(open(bp, encoding='utf-8'))['questions']}
    base = {q['n']: q for q in json.load(open(pp, encoding='utf-8'))['questions']}
    doc = json.load(open(f, encoding='utf-8'))
    changed = False
    for q in doc['questions']:
        n = q['n']
        b, t = base.get(n), theirs.get(n)
        if not b or not t:
            continue
        for k, tv in t.items():
            bv = b.get(k, '<absent>')
            if tv == bv:
                continue                      # the patch did not touch this field
            mv = q.get(k, '<absent>')
            # round 8 added one generic provenance line to every own answer; the patch's
            # real explanation ends with "Solved from handout" and says it better, so a
            # difference that is only that line is not a collision
            if k == 'details' and isinstance(mv, list) and isinstance(bv, list) and isinstance(tv, list):
                if [x for x in mv if not str(x).startswith('The site solved this one:')] == bv:
                    q[k] = tv; taken += 1; changed = True; continue
            if mv != bv:
                conflicts.append((stem + ':' + n, k, str(mv)[:70], str(tv)[:70]))
                kept += 1
                continue
            q[k] = tv
            taken += 1
            changed = True
    if changed:
        raw = open(f, encoding='utf-8').read()
        open(f, 'w', encoding='utf-8').write(
            json.dumps(doc, ensure_ascii=False) + ('\n' if raw.endswith('\n') else ''))
print('fields taken from the patch:', taken)
print('fields kept because this copy decided them:', kept)
for c in conflicts[:20]:
    print('  collision', c)
