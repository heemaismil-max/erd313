#!/usr/bin/env python3
"""Night-shift round 2 (see NIGHT-LEDGER.md). Same rules as night_patch.py,
but every patch asserts the value it expects before writing."""
import json, glob, os, sys, hashlib

DATA = 'data'
SKIP = {'index', 'slim', 'slimtext'}
files = {}
for f in sorted(glob.glob(os.path.join(DATA, '*.csv'))):
    stem = os.path.basename(f)[:-4]
    if stem in SKIP:
        continue
    files[stem] = json.load(open(f, encoding='utf-8'))
for stem, obj in files.items():
    raw = open(os.path.join(DATA, stem + '.csv'), encoding='utf-8').read()
    assert json.dumps(obj, ensure_ascii=False) + ('\n' if raw.endswith('\n') else '') == raw, stem
TOTAL = sum(len(o['questions']) for o in files.values())

def find(qid):
    s, n = qid.split(':')
    for q in files[s]['questions']:
        if q['n'] == n:
            return q
    sys.exit('missing ' + qid)

LOG = []
def setf(qid, expect, **fields):
    q = find(qid)
    for k, v in expect.items():
        assert q.get(k) == v, '%s.%s is %r, expected %r' % (qid, k, q.get(k), v)
    before = {k: q.get(k, '<absent>') for k in fields}
    for k, v in fields.items():
        if v is None:
            q.pop(k, None)
        else:
            q[k] = v
    LOG.append({'id': qid, 'before': before, 'after': fields})

def drop_option(qid, needle, reason):
    q = find(qid)
    hits = [i for i, o in enumerate(q['o']) if needle.lower() in o.lower()]
    assert len(hits) == 1, '%s: %d options match %r' % (qid, len(hits), needle)
    i = hits[0]
    before = list(q['o']); beforec = q['c']
    q['o'].pop(i)
    if q['c'] > i:
        q['c'] -= 1
    LOG.append({'id': qid, 'reason': reason,
                'before': {'o': before, 'c': beforec}, 'after': {'o': q['o'], 'c': q['c']}})

def add_detail(qid, line):
    q = find(qid)
    before = list(q.get('details') or [])
    assert line not in before
    q['details'] = before + [line]
    LOG.append({'id': qid, 'before': {'details': before}, 'after': {'details': q['details']}})

# --- quarantine convention: an incomplete item carries no key, only incompleteKey
setf('R61:2915', {'c': 3, 'incomplete': True}, c=-1, incompleteKey=3)
setf('R62:2922', {'c': 0, 'incomplete': True}, c=-1, incompleteKey=0)
setf('R63:2927', {'c': 3, 'incomplete': True}, c=-1, incompleteKey=3)

# --- settled duplicate verdicts
drop_option('R51:3744', 'LH is necessary for final follicular growth',
            'extra true option after the "All of the above" key; removing it leaves the key meaning all remaining options')
drop_option('R54:2866', 'None are correct',
            '"All are correct" swallowed a false statement; the dead "None" option goes')
add_detail('R53:1754',
           'The handout lists relaxing the pelvic ligaments to facilitate labour among estrogen\'s functions in pregnancy, which is why the combined option is the key.')
for qid in ('R55:1752', 'R55:2335', 'R55:2503'):
    add_detail(qid, 'Progesterone falls as well; the handout treats estrogen as the dominant inhibitor of lactogenesis, and that is the keyed answer.')

# --- L25:1335: two true distractors, both replaced with statements the handout contradicts
setf('L25:1335', {'c': 1, 'o': ["Many tumors have a 1p deletion", "It can cause hypertension",
                               "It is usually an aggressive, malignant tumor",
                               "It is derived from mesodermal cells",
                               "It occurs in the adrenal cortex"]},
     o=["It is bilateral in most patients", "It can cause hypertension",
        "It is usually an aggressive, malignant tumor",
        "It is derived from mesodermal cells",
        "It occurs in the adrenal cortex"])

# --- audio: delete every recording no section points at
audio_dir = os.path.join(DATA, 'explain', 'audio')
refs = set()
for f in glob.glob(os.path.join(DATA, 'explain', '*.json')):
    d = json.load(open(f, encoding='utf-8'))
    for s in d.get('sections') or []:
        a = s.get('audio') or {}
        if isinstance(a, dict) and a.get('file'):
            refs.add(a['file'])
orphans = sorted(x for x in os.listdir(audio_dir)
                 if x.lower().endswith(('.mp3', '.m4a')) and x not in refs)
removed = []
for name in orphans:
    p = os.path.join(audio_dir, name)
    size = os.path.getsize(p)
    h = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:12]
    if '--dry' not in sys.argv:
        os.remove(p)
    removed.append((name, size, h))

changed = []
for stem, obj in files.items():
    p = os.path.join(DATA, stem + '.csv')
    raw = open(p, encoding='utf-8').read()
    new = json.dumps(obj, ensure_ascii=False) + ('\n' if raw.endswith('\n') else '')
    if new != raw:
        if '--dry' not in sys.argv:
            open(p, 'w', encoding='utf-8').write(new)
        changed.append(stem)

after = sum(len(json.load(open(os.path.join(DATA, s + '.csv'), encoding='utf-8'))['questions']) for s in files)
assert after == TOTAL, (after, TOTAL)
print('round2 patches:', len(LOG), 'files:', sorted(changed))
print('orphan recordings:', len(removed))
for r in removed:
    print('  ', r)
with open('/tmp/night_log2.json', 'w', encoding='utf-8') as f:
    json.dump({'patches': LOG, 'recordings': removed}, f, ensure_ascii=False, indent=1)
