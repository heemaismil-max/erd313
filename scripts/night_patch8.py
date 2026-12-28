#!/usr/bin/env python3
"""Night-shift round 8: mark every answer the site wrote itself (NIGHT-LEDGER.md).

His rule: where there is no official key the site may solve the question, but it
must say that it solved it. Items carrying own:true are the site's own answers;
any that never say so get one line saying it.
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
LINE=('The site solved this one: the source gives no usable key, so this answer is the site\'s own, '
      'checked against the lecture handout. It is not the faculty\'s key.')
LOG=[]
for stem,obj in files.items():
    for q in obj['questions']:
        if not q.get('own'): continue
        blob=' '.join((q.get('details') or [])+[q.get('correction') or ''])
        if re.search(r'solved|AI|the site|site\'s own|handout', blob, re.I): continue
        d=list(q.get('details') or [])
        d.append(LINE)
        q['details']=d
        LOG.append({'id':'%s:%s'%(stem,q['n']),'before':{'details':len(d)-1},'after':{'details':len(d)},
                    'reason':'answer is the site\'s own but nothing said so'})
for stem,obj in files.items():
    p=os.path.join(DATA,stem+'.csv'); raw=open(p,encoding='utf-8').read()
    new=json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')
    if new!=raw: open(p,'w',encoding='utf-8').write(new)
after=sum(len(json.load(open(os.path.join(DATA,s+'.csv'),encoding='utf-8'))['questions']) for s in files)
assert after==TOTAL
json.dump(LOG,open('/tmp/night_log8.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('provenance notes added:',len(LOG))
