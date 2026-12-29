#!/usr/bin/env python3
"""Night-shift round 11: put the site's own written questions last (NIGHT-LEDGER.md).

His rule: the important questions come first and the site's own written ones last.
The lecture page renders the file order, so the order in the file is what he meets.
Meta cards stay first; everything else keeps its relative order.
"""
import json, glob, os, sys
DATA='data'; SKIP={'index','slim','slimtext','slides'}
files={}
for f in sorted(glob.glob(os.path.join(DATA,'*.csv'))):
    stem=os.path.basename(f)[:-4]
    if stem not in SKIP: files[stem]=json.load(open(f,encoding='utf-8'))
for stem,obj in files.items():
    raw=open(os.path.join(DATA,stem+'.csv'),encoding='utf-8').read()
    assert json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')==raw, stem
TOTAL=sum(len(o['questions']) for o in files.values())
moved=0; touched=[]
for stem,obj in files.items():
    qs=obj['questions']
    meta=[q for q in qs if q.get('meta')]
    # the rule is about the items that carry no source label at all: they render as
    # "From the practice set" and currently open the lecture ahead of the past papers
    # only the written ones that carry no source label: 251 of the 1,305 unsourced items.
    # The 1,054 unsourced multiple-choice questions are the lecture's own bank and stay where they are.
    own_written=[q for q in qs if not q.get('meta') and not (q.get('src') or '').strip() and not q.get('o')]
    rest=[q for q in qs if not q.get('meta') and q not in own_written]
    if not own_written: continue
    before=[q['n'] for q in qs]
    new=meta+rest+own_written
    after=[q['n'] for q in new]
    if before!=after:
        obj['questions']=new
        moved+=len(own_written); touched.append((stem,len(own_written)))
        assert sorted(before)==sorted(after)
for stem,obj in files.items():
    p=os.path.join(DATA,stem+'.csv'); raw=open(p,encoding='utf-8').read()
    new=json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')
    if new!=raw: open(p,'w',encoding='utf-8').write(new)
after=sum(len(json.load(open(os.path.join(DATA,s+'.csv'),encoding='utf-8'))['questions']) for s in files)
assert after==TOTAL
print('lectures reordered:',len(touched),'| own written items moved to the end:',moved)
print('  first five:',touched[:5])
