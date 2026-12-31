import json,re,sys
DRY = '--apply' not in sys.argv
p4=json.load(open('/downloads/pass4-citations.json',encoding='utf-8'))['items']
# only the handout-reference class; over-deck citations need the right page, left for the writers
hand=[r for r in p4 if r['handout_lecture']]
by=dict()
for r in hand: by.setdefault(r['lecture'],[]).append(r)
RULES=[
 (re.compile(r'(?i)^handout:\s*lecture\s*\d+\s*\([^)]*\)\s*,\s*handout\s*p\.?\s*[\d\-\s]+\s*,\s*(slides?\s*[\d\-\s]+)\s*(.*)$'),
  lambda m: (m.group(1).strip().capitalize().replace('slides','Slides').replace('slide','Slide') + (' ' + m.group(2).strip() if m.group(2).strip() else '')).strip()),
 (re.compile(r'(?i)^handout:\s*lecture\s*\d+\s*\([^)]*\)\s*,\s*deck\s*pp?\.?\s*([\d\-\s]+)\s*(.*)$'),
  lambda m: ('Slide ' + m.group(1).strip() + (' ' + m.group(2).strip() if m.group(2).strip() else '')).strip()),
 (re.compile(r'(?i)^handout:\s*lecture\s*\d+\s*\([^)]*\)\s*,\s*(slides?\s*[\d\-\s]+)\s*(.*)$'),
  lambda m: (m.group(1).strip().capitalize().replace('slides','Slides').replace('slide','Slide') + (' ' + m.group(2).strip() if m.group(2).strip() else '')).strip()),
]
changes=[]; dropped=[]; left=[]
for lec,rows in by.items():
    doc=json.load(open(f'data/explain/{lec}.json',encoding='utf-8')) if False else None
    pass
# operate on lecture question files
bank={}
for lec in by:
    bank[lec]=json.load(open(f'data/{lec}.csv',encoding='utf-8'))
for lec,rows in by.items():
    qs={q['n']:q for q in bank[lec].get('questions') or []}
    for r in rows:
        q=qs.get(r['n'])
        if not q: continue
        lines=q.get('details') or []
        i=r['line_index']
        if i>=len(lines) or lines[i]!=r['line']:
            left.append((lec,r['n'],'line moved since the list was built')); continue
        new=None
        for rx,fn in RULES:
            m=rx.match(lines[i].strip())
            if m: new=fn(m); break
        if new is None:
            left.append((lec,r['n'],lines[i][:60])); continue
        if new.strip():
            changes.append((lec,r['n'],lines[i],new))
            lines[i]=new
        else:
            dropped.append((lec,r['n'],lines[i]))
            lines.pop(i)
        q['details']=lines
print(f'would change {len(changes)}, drop {len(dropped)}, leave {len(left)}')
for c in changes[:8]: print('  CHG',c[0],c[1],'\n     -',c[2],'\n     +',c[3])
for d in dropped[:5]: print('  DROP',d[0],d[1],'|',d[2])
for l in left[:5]: print('  LEFT',l)
if not DRY:
    for lec in bank:
        json.dump(bank[lec],open(f'data/{lec}.csv','w',encoding='utf-8'),ensure_ascii=False)
    print('APPLIED')
