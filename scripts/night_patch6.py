#!/usr/bin/env python3
"""Night-shift round 6: anatomy/histology design and consistency (NIGHT-LEDGER.md)."""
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
def setf(qid,expect,**fields):
    s,n=qid.split(':'); q=[x for x in files[s]['questions'] if x['n']==n][0]
    for k,v in expect.items(): assert q.get(k)==v,(qid,k,q.get(k),v)
    before={k:q.get(k,'<absent>') for k in fields}
    for k,v in fields.items(): q[k]=v
    LOG.append({'id':qid,'before':before,'after':fields})

setf('R47:2337', {'c':3}, c=0,
     correction="Keyed to testicular neoplasm rather than infertility, on the sibling rule: the same scenario is keyed testicular neoplasm at R47:1896 and R47:3389, and the handout lists both complications without ranking them.")
setf('R35:3140', {'o':["Tubuli recti.","Rete testis.","Ductus epididymis.","Ductuli efferents.","Vas deference"],'c':2},
     o=["Tubuli recti.","Rete testis.","Ductus epididymis.","Ductuli efferents.","Seminiferous tubules"])
setf('R43:469', {'o':["The internal iliac artery","The ovarian artery","The superior rectal artery","The median sacral artery only"],'c':1},
     o=["The internal iliac artery","The ovarian artery","The superior rectal artery","The obturator artery"],
     details=["The ovarian artery arises from the abdominal aorta and reaches the pelvis through the suspensory ligament.",
              "The internal iliac and the obturator arteries come from the internal iliac system, not the aorta.",
              "The median sacral is also a branch of the aorta, and the superior rectal is the continuation of the inferior mesenteric."])
setf('R44:2798', {'o':["Bulb of clitoris","Bulbourethral glands","Seminal vesicle","Corpus spongiosum","Prostate"],'c':3},
     o=["Bulb of clitoris","Bulbourethral glands","Seminal vesicle","Bulb of penis","Prostate"],
     details=["The male superficial perineal pouch holds the root of the penis: the bulb of the penis, the two crura, and the three muscles that cover them. The corpus spongiosum is the continuation of the bulb in the body of the penis, not a structure of the pouch."])
setf('R44:4017', {'o':["Prostate","Bulbourethral gland","Seminal vesicle","Corpus spongiosum","Bulb of clitoris"],'c':3},
     o=["Prostate","Bulbourethral gland","Seminal vesicle","Bulb of penis","Bulb of clitoris"])
setf('R42:1871', {'o':["Limit the growth of ovarian follicles.","Cause cervical mucous to become thicker and more acidic.","Retard ductal proliferation in the breast.","Produce glandular proliferation in the breast.","Produce cyclic changes in the vagina and endometrium."],'c':4},
     o=["Cause thinning and atrophy of the endometrium.","Cause cervical mucous to become thicker and more acidic.","Retard ductal proliferation in the breast.","Produce glandular proliferation in the breast.","Produce cyclic changes in the vagina and endometrium."])
setf('R43:3643', {'c':3}, o=["The visceral layer of pelvic fascia forms important ligaments that help support the uterus.",
     "The levator ani muscle arises from a thickening of the obturator internus fascia",
     "The levator ani muscle is innervated by the fourth sacral nerve and by the inferior rectal branch of the pudendal nerve",
     "The pelvic diaphragm is strong and has no openings.",
     "In the pelvis, the fascia is divided into parietal and visceral layers"])
for stem,obj in files.items():
    p=os.path.join(DATA,stem+'.csv'); raw=open(p,encoding='utf-8').read()
    new=json.dumps(obj,ensure_ascii=False)+('\n' if raw.endswith('\n') else '')
    if new!=raw: open(p,'w',encoding='utf-8').write(new)
after=sum(len(json.load(open(os.path.join(DATA,s+'.csv'),encoding='utf-8'))['questions']) for s in files)
assert after==TOTAL
json.dump(LOG,open('/tmp/night_log6.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('round6 patches:',len(LOG))
