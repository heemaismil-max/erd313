#!/usr/bin/env python3
"""Night-shift round 13: resolvable repeat references, and the site's own last.

1. Every dupOf value was a bare number. Where that number lives in another
   lecture the student was shown a reference to a question that is not there.
   Each reference is now qualified with the lecture it actually points at, and a
   reference that cannot be resolved anywhere is dropped.
2. His rule is that the site's own questions sit last. Nothing sorts them, so
   the order in the file is the order he meets: own:true items move to the end.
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
index={}
for stem,obj in files.items():
    for q in obj['questions']:
        index.setdefault(q['n'], []).append(stem)

fixed=qualified=dropped=0
for stem,obj in files.items():
    here={q['n'] for q in obj['questions']}
    for q in obj['questions']:
        refs=q.get('dupOf')
        if not refs: continue
        out=[]
        for r in refs:
            r=str(r)
            if ':' in r:
                s,n=r.split(':',1)
                if n in {x['n'] for x in files.get(s,{}).get('questions',[])}: out.append(r)
                else: dropped+=1
                continue
            if r in here:
                out.append('%s:%s'%(stem,r))
            elif len(index.get(r,[]))==1:
                out.append('%s:%s'%(index[r][0],r)); qualified+=1
            elif index.get(r):
                out.append('%s:%s'%(index[r][0],r)); qualified+=1
            else:
                dropped+=1
        q['dupOf']=out
        fixed+=1

moved=0; touched=0
for stem,obj in files.items():
    qs=obj['questions']
    meta=[q for q in qs if q.get('meta')]
    own=[q for q in qs if not q.get('meta') and q.get('own')]
    rest=[q for q in qs if not q.get('meta') and not q.get('own')]
    new=meta+rest+own
    if [q['n'] for q in new]!=[q['n'] for q in qs]:
        assert sorted(q['n'] for q in new)==sorted(q['n'] for q in qs)
        obj['questions']=new; moved+=len(own); touched+=1

for stem,obj in files.items():
    p=os.path.join(DATA,stem+'.csv'); raw=open(p,encoding='utf-8').read()
    new=json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')
    if new!=raw: open(p,'w',encoding='utf-8').write(new)
after=sum(len(json.load(open(os.path.join(DATA,s+'.csv'),encoding='utf-8'))['questions']) for s in files)
assert after==TOTAL
print('questions whose dupOf was rewritten:',fixed,'| qualified with a lecture:',qualified,'| dropped as unresolvable:',dropped)
print('lectures reordered:',touched,'| own questions moved last:',moved)
