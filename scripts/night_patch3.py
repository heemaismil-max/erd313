#!/usr/bin/env python3
"""Night-shift round 3: reproductive lane keys, P69/P70 placement (NIGHT-LEDGER.md)."""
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
def find(qid):
    s,n=qid.split(':')
    for q in files[s]['questions']:
        if q['n']==n: return q
    sys.exit('missing '+qid)
LOG=[]
def setf(qid,expect,**fields):
    q=find(qid)
    for k,v in expect.items(): assert q.get(k)==v,(qid,k,q.get(k),v)
    before={k:q.get(k,'<absent>') for k in fields}
    for k,v in fields.items():
        if v is None: q.pop(k,None)
        else: q[k]=v
    LOG.append({'id':qid,'before':before,'after':fields})
def move(qid,dest):
    s,n=qid.split(':'); q=find(qid)
    files[s]['questions'].remove(q); q['p']=dest; files[dest]['questions'].append(q)
    LOG.append({'id':qid,'before':{'file':s,'p':s},'after':{'file':dest,'p':dest}})

setf('R45:583', {'c':3}, o=["Contains the sperm",
    "Is alkaline and neutralises vaginal acid",
    "Is only a lubricant",
    "Is rich in fructose, prostaglandins and fibrinogen and provides about 60% of the ejaculate"],
  details=["The seminal vesicle secretion is rich in fructose (an energy source for the sperm), prostaglandins and fibrinogen, and makes up about 60% of the ejaculate (handout slide 7).",
           "The clotting enzyme and profibrinolysin belong to the prostate secretion, not the seminal vesicle (handout slide 8): the enzyme clots the seminal fibrinogen and profibrinolysin dissolves the clot after 15 to 30 minutes.",
           "The prostate's alkaline fluid neutralises vaginal acidity, and the bulbourethral glands lubricate."],
  ar="إفراز الحويصل المنوي غني بالفركتوز والبروستاجلاندينات والفبرينوجين وبيمثل حوالي ٦٠٪ من السائل المنوي، أما إنزيم التجلط والبروفبرينوليسين فمن إفراز البروستاتا.")

setf('R45:274', {'c':2}, o=["Contains fructose, which is the main energy source for the sperm",
    "Is acidic and makes up most of the semen",
    "Is an alkaline milky fluid at about pH 7.5 that makes up about 30% of the semen",
    "Is only for lubrication"],
  details=["The prostate secretion is an alkaline milky fluid at about pH 7.5, makes up about 30% of the semen and neutralises the acidity of the vaginal secretion (handout slide 8).",
           "It also carries the clotting enzyme, which clots the seminal fibrinogen, and profibrinolysin, which dissolves the clot after 15 to 30 minutes so the sperm can move.",
           "Fructose, prostaglandins and fibrinogen are the seminal vesicle's contribution (about 60% of the ejaculate), and the bulbourethral glands give the mucoid lubricating secretion."])

# 1989 is a Final 2023 written question with no papers label, so the paper page never showed it
setf('L29:1989', {'src':'Quiz question'}, papers=['Final 2023 written'])

# nine P70 contraception items that were copied into P69 with their options stripped
for n in ('2976','2977','2978','2979','2980','2981','2982','2983','2984'):
    move('P69:'+n,'P70')

for stem,obj in files.items():
    p=os.path.join(DATA,stem+'.csv'); raw=open(p,encoding='utf-8').read()
    new=json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')
    if new!=raw and '--dry' not in sys.argv: open(p,'w',encoding='utf-8').write(new)
after=sum(len(json.load(open(os.path.join(DATA,s+'.csv'),encoding='utf-8'))['questions']) for s in files)
assert after==TOTAL,(after,TOTAL)
print('round3 patches:',len(LOG),'total unchanged:',TOTAL)
json.dump(LOG,open('/tmp/night_log3.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
