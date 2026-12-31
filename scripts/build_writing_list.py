import json,glob,os,re,collections
idx=json.load(open('data/index.csv'))['lectures']; deck={k:v['slides'] for k,v in idx.items()}
PROV=[('handout_ref',re.compile(r'(?i)^\s*handout:?\s*lecture\s*\d+')),
      ('from_gd',re.compile(r'(?i)^\s*from:\s*GD\b')),
      ('from_quiz',re.compile(r'(?i)^\s*from:\s*(quiz question|formative|mid|final)')),
      ('question_bank',re.compile(r'(?i)^\s*from the \d{4} question bank')),
      ('site_solved',re.compile(r'(?i)the site (solved|restored|marks|will not)')),
      ('transcribed',re.compile(r'(?i)\b(transcrib\w*|by eye)\b')),
      ('restored',re.compile(r'(?i)\b(restored|retyped|rebuilt|re-?imported|pasted)\b')),
      ('no_key_note',re.compile(r'(?i)(no answer key|key (is )?not recorded|not recorded in the source|cannot be answered as printed|pasted into this prompt)')),
      ('incomplete_note',re.compile(r'(?i)(source incomplete|cut off|cut here|page break|incomplete in the source)')),
      ('bare_reference',re.compile(r'(?i)^\s*(slides?|pp?\.)\s*[\d\-\s,;]+\s*$')),
      ('appended_src',re.compile(r'(?i)\b(answered from|from the deck|per the handout|see slide)\b'))]
def prov(line):
    return [n for n,rx in PROV if rx.search(line)]
bank={}
for f in sorted(glob.glob('data/*.csv')):
    lec=os.path.basename(f)[:-4]
    if lec in ('slides','index','slim','slimtext'): continue
    bank[lec]=json.load(open(f,encoding='utf-8'))
A=[];B=[]
for lec,d in bank.items():
    for q in (d.get('questions') or []):
        lines=[l for l in (q.get('details') or []) if isinstance(l,str) and l.strip()]
        if not lines: continue
        tags=[prov(l) for l in lines]
        if not any(tags): continue
        c=q.get('c'); o=q.get('o') or []
        key_text=o[c] if isinstance(c,int) and 0<=c<len(o) else None
        rec={'lecture':lec,'n':q['n'],'stem12':' '.join((q.get('prompt') or '').split()[:12]),
             'key_index':c,'key_text':key_text,
             'key_state':('mcq' if key_text else ('written_no_key' if c==-1 else 'none')),
             'deck_pages':deck.get(lec),
             'lines':[{'text':l,'provenance':bool(t),'kinds':t} for l,t in zip(lines,tags)],
             'src':q.get('src') or None}
        (B if any(not t for t in tags) else A).append(rec)
prev=json.load(open('/downloads/writing-list.json',encoding='utf-8'))
prevkeys={(r['lecture'],r['n']) for r in prev['A']+prev['B']}
new=[r for r in A+B if (r['lecture'],r['n']) not in prevkeys]
def summ(rows):
    c=collections.Counter(r['lecture'] for r in rows); return {k:c[k] for k in sorted(c)}
out={'generated':'2026-12-31','version':2,
     'note':'Every line is marked provenance true/false. Set A = no teaching at all. Set B = teaching plus provenance lines. Includes the "From: GD ..." shape the first list missed.',
     'counts':{'A':len(A),'B':len(B),'total':len(A)+len(B),'new_since_v1':len(new)},
     'by_lecture':{'A':summ(A),'B':summ(B),'new':summ(new)},
     'A':sorted(A,key=lambda r:(r['lecture'],int(r['n']))),'B':sorted(B,key=lambda r:(r['lecture'],int(r['n']))),
     'new_since_v1':sorted([{'lecture':r['lecture'],'n':r['n'],'set':('A' if r in A else 'B')} for r in new],key=lambda r:(r['lecture'],int(r['n'])))}
json.dump(out,open('/downloads/writing-list-v2.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
L=['# Writing list v2','',
   f"Set A (no teaching at all): {len(A)} questions. Set B (teaching plus provenance lines): {len(B)}. Total {len(A)+len(B)}.",
   f"New since v1: {len(new)} questions. v1 had {prev['counts']['A']} + {prev['counts']['B']} = {prev['counts']['A']+prev['counts']['B']}.",
   'Every line carries provenance true/false so a writer never has to guess which lines to replace.','',
   '| lecture | A | B | new |','|---|---|---|---|']
ba,bb,bn=out['by_lecture']['A'],out['by_lecture']['B'],out['by_lecture']['new']
for lec in sorted(set(ba)|set(bb)):
    L.append(f"| {lec} | {ba.get(lec,0)} | {bb.get(lec,0)} | {bn.get(lec,0)} |")
open('/downloads/writing-list-v2-summary.md','w',encoding='utf-8').write('\n'.join(L)+'\n')
print('A',len(A),'B',len(B),'total',len(A)+len(B),'new',len(new))
print('kinds:',dict(collections.Counter(k for r in A+B for l in r['lines'] for k in l['kinds']).most_common()))
