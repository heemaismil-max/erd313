#!/usr/bin/env python3
"""Night-shift round 7: copy model answers from the answered twin (NIGHT-LEDGER.md).

The twin list is Appendix A of the written-question audit. Only rows whose shape
is "written" and that name a twin are applied; the source labels on the target
are left exactly as they are.
"""
import json, glob, os, re, sys
DATA='data'; SKIP={'index','slim','slimtext','slides'}
AUDIT='/downloads/erd313-written-questions-audit-52e2b145.md'
files={}
for f in sorted(glob.glob(os.path.join(DATA,'*.csv'))):
    stem=os.path.basename(f)[:-4]
    if stem not in SKIP: files[stem]=json.load(open(f,encoding='utf-8'))
for stem,obj in files.items():
    raw=open(os.path.join(DATA,stem+'.csv'),encoding='utf-8').read()
    assert json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')==raw, stem
TOTAL=sum(len(o['questions']) for o in files.values())
def find(qid):
    s,n=qid.split(':')
    for q in files[s]['questions']:
        if q['n']==n: return q
    return None

rows=[]
for line in open(AUDIT,encoding='utf-8'):
    m=re.match(r'\|\s*([A-Z0-9]+):(\d+)\s*\|\s*([^|]*)\|\s*([a-z]+)\s*\|\s*([A-Z0-9]+:\d+|-)\s*\|', line)
    if m: rows.append({'id':m.group(1)+':'+m.group(2),'shape':m.group(4).strip(),'twin':m.group(5).strip()})
print('audit rows:', len(rows))

LOG=[]; skipped=[]
for r in rows:
    if r['shape']!='written' or r['twin']=='-': continue
    q=find(r['id']); tw=find(r['twin'])
    if not q or not tw: skipped.append((r['id'],r['twin'],'missing')); continue
    if (q.get('items') or []): skipped.append((r['id'],r['twin'],'already answered')); continue
    if not (tw.get('items') or []): skipped.append((r['id'],r['twin'],'twin has no answer')); continue
    before={'items':q.get('items'),'t':q.get('t'),'details':q.get('details')}
    q['items']=list(tw['items'])
    q['t']=q.get('t') or 'mention'
    d=list(q.get('details') or [])
    note='Model answer copied from the answered copy of this sub-question at %s.' % r['twin']
    if note not in d: d.append(note)
    q['details']=d
    LOG.append({'id':r['id'],'twin':r['twin'],'before':before,'after':{'items':q['items'],'t':q['t'],'details':q['details']},
                'reason':'written question had no model answer; the same sub-question is answered at %s' % r['twin']})
for stem,obj in files.items():
    p=os.path.join(DATA,stem+'.csv'); raw=open(p,encoding='utf-8').read()
    new=json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')
    if new!=raw: open(p,'w',encoding='utf-8').write(new)
after=sum(len(json.load(open(os.path.join(DATA,s+'.csv'),encoding='utf-8'))['questions']) for s in files)
assert after==TOTAL
json.dump(LOG,open('/tmp/night_log7.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('answers copied:', len(LOG), '| skipped:', len(skipped))
for s in skipped[:10]: print('  ', s)
