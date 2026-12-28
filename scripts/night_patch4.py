#!/usr/bin/env python3
"""Night-shift round 4: True/False verdicts and the written path (NIGHT-LEDGER.md)."""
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
LOG=[]
TF=['L04:995','L07:1014','L15:1187','L28:996','L31:4235','L31:4236','L31:4237','L31:4238','L31:4239','P04:1046','P05:1050']
for qid in TF:
    s,n=qid.split(':')
    q=[x for x in files[s]['questions'] if x['n']==n][0]
    assert q.get('t')=='tf' and not q.get('o'), qid
    assert q['c'] in (0,1), (qid,q['c'])
    before={'o':q.get('o'),'t':q.get('t'),'c':q['c']}
    q['o']=['True','False']
    q.pop('t',None)
    LOG.append({'id':qid,'before':before,'after':{'o':['True','False'],'t':None,'c':q['c']},
                'reason':'a True/False item with no options sat on the written path, so the verdict was computed from c=-1 and every answer was marked wrong; with the two options in place it grades on c'})
WRITTEN=['L11:2557','L12:2540','L31:2102','M59:2517','R35:2467','R41:2496','R47:2295']
for qid in WRITTEN:
    s,n=qid.split(':')
    q=[x for x in files[s]['questions'] if x['n']==n][0]
    assert not q.get('o') and q.get('c')==-1 and 't' not in q, qid
    q['t']='mention'
    LOG.append({'id':qid,'before':{'t':'<absent>'},'after':{'t':'mention'},
                'reason':'written item missing the field that puts it on the written path, so it rendered on the multiple-choice path with no way to answer'})
for stem,obj in files.items():
    p=os.path.join(DATA,stem+'.csv'); raw=open(p,encoding='utf-8').read()
    new=json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')
    if new!=raw: open(p,'w',encoding='utf-8').write(new)
after=sum(len(json.load(open(os.path.join(DATA,s+'.csv'),encoding='utf-8'))['questions']) for s in files)
assert after==TOTAL
json.dump(LOG,open('/tmp/night_log4.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('round4 patches:',len(LOG),'total unchanged:',TOTAL)
