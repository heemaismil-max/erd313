#!/usr/bin/env python3
"""Night-shift round 12: one bullet per point in a written answer (NIGHT-LEDGER.md).

The self-marking checklist ticks one item at a time, so an answer delivered as a
single blob cannot be marked point by point. This splits the items that carry
three or more numbered points into one item each, keeping every character.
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
SPLIT=re.compile(r'(?=(?:^|\s)(?:\d[.)]|\(\d\))\s)')
LOG=[]
for stem,obj in files.items():
    for q in obj['questions']:
        items=q.get('items') or []
        out=[]
        for it in items:
            marks=re.findall(r'(?:^|\s)(?:\d[.)]|\(\d\))', it)
            if len(marks)<3:
                out.append(it); continue
            parts=[p.strip() for p in SPLIT.split(it) if p.strip()]
            if len(parts)<3:
                out.append(it); continue
            before_len=len(it); after_len=sum(len(p) for p in parts)
            assert after_len <= before_len + len(parts)*2, (stem,q['n'])
            out.extend(parts)
            LOG.append({'id':'%s:%s'%(stem,q['n']),'before':{'items':len(items)},'after':{'items':len(out)},
                        'reason':'answer delivered as one blob; split into one item per numbered point so the checklist can be ticked point by point'})
        if out!=items: q['items']=out
for stem,obj in files.items():
    p=os.path.join(DATA,stem+'.csv'); raw=open(p,encoding='utf-8').read()
    new=json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')
    if new!=raw: open(p,'w',encoding='utf-8').write(new)
after=sum(len(json.load(open(os.path.join(DATA,s+'.csv'),encoding='utf-8'))['questions']) for s in files)
assert after==TOTAL
json.dump(LOG,open('/tmp/night_log12.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('answers split:',len(LOG))
