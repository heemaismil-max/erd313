#!/usr/bin/env python3
"""Night-shift round 9: embryology and androgens lane (NIGHT-LEDGER.md)."""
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
LOG=[]
def setf(qid,expect,**fields):
    s,n=qid.split(':'); q=[x for x in files[s]['questions'] if x['n']==n][0]
    for k,v in expect.items(): assert q.get(k)==v,(qid,k,q.get(k),v)
    before={k:q.get(k,'<absent>') for k in fields}
    for k,v in fields.items(): q[k]=v
    LOG.append({'id':qid,'before':before,'after':fields})

setf('P48:291', {'c':2}, o=['Sperm production','Normal maturation in the male',
    'Increased bone resorption','Increased synthesis of muscle proteins and haemoglobin'])
setf('E39:2761', {'c':1}, prompt='The upper two-thirds of the vagina develops from')
setf('E39:3638', {'c':1}, prompt='The upper two-thirds of vagina develops from')
setf('E39:2756', {'c':3}, prompt='Which of the following is a derivative of the paramesonephric duct in males?')
setf('E39:781', {'c':0}, o=['Primary oocytes arrest at the diplotene stage of meiosis I and stay there until fertilisation',
    'Have completed meiosis II and are ready to be fertilised',
    'Are still multiplying continuously, and stop only at birth','Have become spermatogonia'])
setf('E38:4339', {'c':-1}, prompt='Enumerate the three primary cell types in the gonadal ridge that develop the gonad.')
for qid in ('E39:4343','E39:4344'):
    s,n=qid.split(':'); q=[x for x in files[s]['questions'] if x['n']==n][0]
    p=q['prompt']; new=re.sub(r'\s*Answer The Following Questions:.*$','',p,flags=re.I).strip()
    new=re.sub(r'\s+\d\s*$','',new).strip()
    if new!=p:
        q['prompt']=new; LOG.append({'id':qid,'before':{'prompt':p},'after':{'prompt':new},
            'reason':'PDF tail junk after the last complete sub-question'})
for stem,obj in files.items():
    p=os.path.join(DATA,stem+'.csv'); raw=open(p,encoding='utf-8').read()
    new=json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')
    if new!=raw: open(p,'w',encoding='utf-8').write(new)
after=sum(len(json.load(open(os.path.join(DATA,s+'.csv'),encoding='utf-8'))['questions']) for s in files)
assert after==TOTAL
json.dump(LOG,open('/tmp/night_log9.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('round9 patches:',len(LOG))
for e in LOG: print('  ',e['id'],'->',{k:(str(v)[:60]) for k,v in e['after'].items()})
