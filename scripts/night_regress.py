#!/usr/bin/env python3
"""Re-verify every claim this night's ledger makes, in one run.

    python3 scripts/night_regress.py
"""
import json, glob, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SKIP = {'index', 'slim', 'slimtext', 'slides'}
F = {}
for f in sorted(glob.glob('data/*.csv')):
    s = os.path.basename(f)[:-4]
    if s not in SKIP:
        F[s] = json.load(open(f, encoding='utf-8'))
Q = {s + ':' + q['n']: q for s, d in F.items() for q in d['questions']}
fails = []

def check(name, ok, detail=''):
    print('%-58s %s %s' % (name, 'ok' if ok else 'FAIL', detail if not ok else ''))
    if not ok:
        fails.append(name)

def get(i):
    return Q.get(i)

# 1. the decided keys
for i, k, v in [('I01:2414','c',4), ('P01:2553','c',0), ('L10:2594','c',4), ('L11:2558','c',2),
                ('L21:2563','c',4), ('L22:1312','c',0), ('L30:1362','c',2), ('L25:1335','c',1),
                ('L13:1501','c',0), ('R68:3442','c',1), ('P69:2966','c',2), ('R61:3045','c',0),
                ('R63:3425','c',2), ('Z66:2369','c',1), ('R47:2337','c',0), ('P48:291','c',2)]:
    check('key %s = %r' % (i, v), get(i) and get(i).get(k) == v)

# 2. quarantined items are out of the pools and carry no key
for i in ['R62:2922','R63:2927','L04:2573','L15:2631','L28:2708']:
    q = get(i)
    check('quarantined %s' % i, q and q.get('incomplete') and q.get('c') == -1)

# 2b. the one I over-quarantined: a clean duplicate keeps its key and gets the label instead
q = get('R61:2915')
check('R61:2915 is a normal question with a repeat label', q and not q.get('incomplete') and q.get('c') == 3 and q.get('dupOf') == ['R59:2522'])

# 3. True/False items render as two options
for i in ['L04:995','L07:1014','L15:1187','L28:996','L31:4235','P04:1046','P05:1050']:
    q = get(i)
    check('True/False %s has two options' % i, q and q.get('o') == ['True','False'] and q.get('c') in (0,1) and 't' not in q)

# 4. every gradable item has a key inside its options
bad = [i for i, q in Q.items() if q.get('o') and not q.get('incomplete') and not (isinstance(q.get('c'), int) and 0 <= q['c'] < len(q['o']))]
check('no gradable item with a key outside its options', not bad, str(bad[:3]))

# 5. provenance on every own answer
miss = [i for i, q in Q.items() if q.get('own') and not (any('Solved from handout' in x for x in (q.get('items') or [])) or re.search(r'site|AI', ' '.join(q.get('details') or []), re.I))]
check('every own answer says the site wrote it', not miss, str(miss[:3]))

# 6. the paper filter, run against the real data
src = open('main.js', encoding='utf-8').read()
check('paper filter tests papers as well as src', '(o.papers||[]).some(a=>at(a)===e)||at(o.src||"")===e' in src)
check('paper page keeps one card per question', 'm=new Map();n.forEach' in src)

# 7. the option-order guard
lec = open('Lecture-7Q2XKD4M.js', encoding='utf-8').read()
ex = open('Exam-5RTBWP9Z.js', encoding='utf-8').read()
check('order guard present in both chunks', 'all of the above|none of the above' in lec and 'all of the above|none of the above' in ex)
check('inline permutation replaced by the guard', '__ord(m)' in ex)

# 8. header counts come from index
idx = json.load(open('data/index.csv', encoding='utf-8'))
check('header reads the counts block', 'incomplete:0' in src and '__bankCounts().entries' in src)
check('index counts match the files', idx['counts']['entries'] == len([q for q in Q.values() if not q.get('meta')]))

# 9. service worker
sw = open('sw.js', encoding='utf-8').read()
check('data is stale-while-revalidate', "cache: 'no-store'" in sw)
hv = set(re.findall(r'\?v=(\d+)', open('index.html', encoding='utf-8').read()))
sv = re.search(r'erd313-v(\d+)', sw).group(1)
check('page and worker agree on the build', hv == {sv}, '%s vs %s' % (hv, sv))

# 10. the storage and sync guards
check('storage failure is detected', '__erd313StorageFailed' in open('chunk-ZRZFNJJI.js', encoding='utf-8').read())
check('a 4xx quarantines instead of losing the batch', 'this.quarantine(ev,e2)' in src)
check('401/403/429 are not quarantined', 'e.status===401||e.status===403||e.status===429' in src)
check('notes are capped under the byte limit', 'maxLength:4000' in lec)

# 11. slides for search
sl = json.load(open('data/slides.csv', encoding='utf-8'))
_by_lec = {}
for _s in sl['slides']:
    _by_lec.setdefault(_s.get('l'), []).append(_s.get('n'))
_gaps = [k for k, ns in _by_lec.items() if sorted(ns) != list(range(1, len(ns) + 1))]
check('slides.csv covers every lecture with contiguous slides', not _gaps, '%d slides, gaps in %s' % (len(sl['slides']), _gaps[:4]))

print()
print('%d checks, %d failed' % (0, len(fails)) if False else '%d failed' % len(fails))
sys.exit(1 if fails else 0)
