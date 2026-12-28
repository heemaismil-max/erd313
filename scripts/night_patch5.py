#!/usr/bin/env python3
"""Night-shift round 5: paper furniture left inside prompts (NIGHT-LEDGER.md).

Only patterns that cannot be part of a question are touched: a trailing mark
allocation, a letter-spaced heading that contains the word MARKS, a trailing
GOOD LUCK, and a leading paper number such as "IX.3-". Every change is logged
with its before and after, and a prompt that would be left empty is refused.
"""
import json, glob, os, re, sys
DATA='data'; SKIP={'index','slim','slimtext','slides'}
files={}
for f in sorted(glob.glob(os.path.join(DATA,'*.csv'))):
    stem=os.path.basename(f)[:-4]
    if stem not in SKIP: files[stem]=json.load(open(f,encoding='utf-8'))
for stem,obj in files.items():
    raw=open(os.path.join(DATA,stem+'.csv'),encoding='utf-8').read()
    assert json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')==raw, stem
TOTAL=sum(len(o['questions']) for o in files.values())

MARKS = re.compile(r'\s*\(\s*\d+\s*(?:1/2|½)?\s*(?:marks?|degrees?)\s*\)\s*$', re.I)
SPACED = re.compile(r'\s*(?:[A-Z]\s+){3,}[A-Z]?\s*[·.\-]?\s*(?:\d\s*[·.\-]?\s*)*(?:M\s*A\s*R\s*K\s*S)?\s*$')
LUCK = re.compile(r'\s*G\s*O\s*O\s*D\s*L\s*U\s*C\s*K\s*$', re.I)
LEADNUM = re.compile(r'^\s*(?:[IVX]{1,4}\s*[.\-]\s*\d{1,2}\s*[-–]\s*|\d{1,3}\s*[-–]\s*(?=\S))')

def clean(p):
    o = p
    for _ in range(4):
        p = MARKS.sub('', p)
        if SPACED.search(p) and 'MARK' in SPACED.search(p).group(0).upper().replace(' ', ''):
            p = p[:SPACED.search(p).start()]
        p = LUCK.sub('', p)
    p = LEADNUM.sub('', p)
    p = re.sub(r'\s{2,}', ' ', p).strip()
    return p, o != p

LOG=[]
for stem, obj in files.items():
    for q in obj['questions']:
        p = q.get('prompt') or ''
        if not p.strip(): continue
        new, changed = clean(p)
        if changed and len(new) >= 12:
            q['prompt'] = new
            LOG.append({'id': '%s:%s' % (stem, q['n']), 'before': {'prompt': p}, 'after': {'prompt': new},
                        'reason': 'paper furniture (mark allocation, letter-spaced heading, GOOD LUCK or leading paper number) left inside the stem; the provenance stays in src/name/papers'})

for stem,obj in files.items():
    p=os.path.join(DATA,stem+'.csv'); raw=open(p,encoding='utf-8').read()
    new=json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')
    if new!=raw and '--dry' not in sys.argv: open(p,'w',encoding='utf-8').write(new)
after=sum(len(json.load(open(os.path.join(DATA,s+'.csv'),encoding='utf-8'))['questions']) for s in files)
assert after==TOTAL
json.dump(LOG,open('/tmp/night_log5.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('prompts cleaned:', len(LOG))
for e in LOG[:12]:
    print('  ', e['id'])
    print('     before:', e['before']['prompt'][-90:])
    print('     after :', e['after']['prompt'][-90:])
