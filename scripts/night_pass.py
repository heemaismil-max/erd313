#!/usr/bin/env python3
"""Night-shift rotation checks: one function per area, each printing a verdict.

    python3 scripts/night_pass.py            # all areas
    python3 scripts/night_pass.py 3 7        # named areas only
"""
import json, glob, os, re, sys
DATA='data'; SKIP={'index','slim','slimtext','slides'}
files={}
for f in sorted(glob.glob(os.path.join(DATA,'*.csv'))):
    stem=os.path.basename(f)[:-4]
    if stem not in SKIP: files[stem]=json.load(open(f,encoding='utf-8'))
QS=[(s,q) for s,o in files.items() for q in o['questions']]
ids={q['n'] for s,q in QS}
MOJI=re.compile(r'â€|Ã[\x80-\xbf]|ï¿½|\ufffd|Ã¢|â€™|â€œ')
def report(n, name, findings, extra=''):
    print('PASS %-2d %-42s %s' % (n, name, 'clean' if not findings else '%d finding(s)' % len(findings)))
    for x in findings[:8]: print('        ', x)
    if extra: print('        ', extra)

def p1():
    f=[]
    for s,q in QS:
        if not str(q.get('prompt') or '').strip(): f.append('%s:%s empty prompt'%(s,q['n']))
        if len(str(q.get('prompt') or ''))<12: f.append('%s:%s very short prompt'%(s,q['n']))
        o=q.get('o') or []
        if any(not str(x).strip() for x in o): f.append('%s:%s empty option'%(s,q['n']))
        if len(o)!=len({x.strip().lower() for x in o}): f.append('%s:%s duplicate option text'%(s,q['n']))
    report(1,'bank structure',f)
def p2():
    f=[]
    for s,q in QS:
        blob=json.dumps(q,ensure_ascii=False)
        if MOJI.search(blob): f.append('%s:%s mojibake'%(s,q['n']))
        if re.search(r'\bundefined\b|\bNaN\b', blob): f.append('%s:%s undefined/NaN in text'%(s,q['n']))
        if q['p']!=s: f.append('%s:%s p=%s'%(s,q['n'],q['p']))
    report(2,'import damage / encoding',f)
def p3():
    f=[]
    for s,q in QS:
        o=q.get('o') or []; c=q.get('c')
        if o and not q.get('incomplete') and not (isinstance(c,int) and 0<=c<len(o)): f.append('%s:%s key out of range'%(s,q['n']))
        if not o and not q.get('incomplete') and c!=-1 and not (q.get('t')=='tf' and c in (0,1)): f.append('%s:%s written with key'%(s,q['n']))
    report(3,'answer-key shape',f)
def p4():
    f=[]
    for s,q in QS:
        for ref in (q.get('dupOf') or []):
            if str(ref) not in ids: f.append('%s:%s dupOf %s missing'%(s,q['n'],ref))
    n=sum(len(q.get('dupOf') or []) for s,q in QS)
    report(4,'duplicate links resolve',f,'%d links'%n)
def p5():
    f=[]
    for s,q in QS:
        img=q.get('img') or ''
        if img and img.startswith('./data/qimg/'):
            if not os.path.exists(img[2:]): f.append('%s:%s missing %s'%(s,q['n'],img))
    report(5,'figure files exist',f)
def p6():
    f=[]
    src=open('sw.js',encoding='utf-8').read()
    core=re.search(r'const CORE ?= ?\[(.*?)\];',src,re.S).group(1)
    paths=re.findall(r'"\./([^"?]+)',core)
    for p in paths:
        if p and not os.path.exists(p): f.append('CORE missing %s'%p)
    report(6,'service worker precache list',f,'%d paths'%len(paths))
def p7():
    f=[]
    tv={'mention','blank','compare','term','vignette','order','odd','tf','match','mcq'}
    for s,q in QS:
        if 't' in q and q['t'] not in tv: f.append('%s:%s t=%r'%(s,q['n'],q['t']))
    report(7,'written-path field values',f)
def p8():
    f=[]
    for s,o in files.items():
        seen={}
        for q in o['questions']:
            if q['n'] in seen: f.append('%s:%s numbered twice'%(s,q['n']))
            seen[q['n']]=1
    report(8,'question numbers unique per lecture',f)
AREAS={1:p1,2:p2,3:p3,4:p4,5:p5,6:p6,7:p7,8:p8}
want=[int(a) for a in sys.argv[1:] if a.isdigit()] or sorted(AREAS)
for n in want: AREAS[n]()
