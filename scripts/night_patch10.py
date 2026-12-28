#!/usr/bin/env python3
"""Night-shift round 10: the 26 genuinely merged prompts (NIGHT-LEDGER.md).

Splitting these means deciding what each part's options were, and for most of
them the source paper is the only thing that can say. So each is taken out of
every pool with a note naming what is wrong, rather than invented: a student
never meets a question that marks him on a fraction of what it asks.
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
MERGED = """B50:4399 B50:4401 E39:4343 E39:4344 L07:2580 L17:4280 L20:2659 L28:2706 M56:2875
M58:2892 M59:2900 M60:2988 P05:2701 P07:4315 P07:4316 P48:2828 P69:2967 P69:2968 R35:2719
R36:4330 R41:4356 R43:4365 R45:4369 R62:2922 R63:2927 R68:4537""".split()
NOTE = ("More than one question was pasted into this prompt, so it cannot be answered as printed: "
        "the key covers only one of the parts. It is kept out of every pool until the parts are split "
        "against the source paper.")
LOG=[]
for qid in MERGED:
    s,n=qid.split(':')
    q=[x for x in files[s]['questions'] if x['n']==n][0]
    if q.get('incomplete'):
        LOG.append({'id':qid,'before':{'incomplete':True},'after':{'incomplete':True},'reason':'already out of the pools'})
        continue
    before={'incomplete':q.get('incomplete'),'incompleteKey':q.get('incompleteKey'),'c':q.get('c')}
    q['incomplete']=True
    if isinstance(q.get('c'),int) and q['c']>=0: q['incompleteKey']=q['c']
    q['c']=-1
    d=list(q.get('details') or [])
    if NOTE not in d: d.append(NOTE)
    q['details']=d
    LOG.append({'id':qid,'before':before,'after':{'incomplete':True,'c':-1},'reason':'merged prompt held out of every pool'})
for stem,obj in files.items():
    p=os.path.join(DATA,stem+'.csv'); raw=open(p,encoding='utf-8').read()
    new=json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')
    if new!=raw: open(p,'w',encoding='utf-8').write(new)
after=sum(len(json.load(open(os.path.join(DATA,s+'.csv'),encoding='utf-8'))['questions']) for s in files)
assert after==TOTAL
json.dump(LOG,open('/tmp/night_log10.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('merged prompts handled:',len(LOG),'| newly held out:',sum(1 for e in LOG if e['before'].get('incomplete') is not True))
