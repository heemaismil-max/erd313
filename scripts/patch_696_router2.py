#!/usr/bin/env python3
"""build 696: a wrong link, a shared search, and two numbers that lied.

  B. #/paper/doesnotexist rendered a real, empty paper ("0 questions ... There are no
     questions in this set on the site yet"), which reads as "coming soon" rather than
     "wrong link". When the bank is loaded and the label matches nothing at all, the
     paper route now says the page does not exist.
  C. #/search?q=... opened with an empty box, so a search could not be shared. The
     page reads q from the address and writes it back as it changes.
  D. /corrections printed "Explanations: 4573 of 4575 (100%)": a gap rounded up to a
     hundred, and "2 missing 1 multiple choice, 1 written" with no separator.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
REF = re.compile(r'\./([A-Za-z0-9_.-]+\.js)')


def one(text, old, new, what):
    n = text.count(old)
    if n != 1:
        sys.exit(f'{what}: expected exactly 1 occurrence, found {n}')
    return text.replace(old, new)


def live_graph():
    seen, todo = set(), ['main.js']
    while todo:
        f = todo.pop()
        if f in seen or not os.path.exists(f):
            continue
        seen.add(f)
        for d in REF.findall(open(f, encoding='utf-8').read()):
            if d not in seen:
                todo.append(d)
    return seen


def main():
    changed = []
    s = open('main.js', encoding='utf-8').read()

    # B: a paper label that exists nowhere is a wrong link, not an empty set
    if '__paperExists' in s:
        print('paper not-found already handled')
    else:
        s = one(s,
                'function __pslug(x){',
                'function __paperExists(e){let s=__pslug(e);'
                'return Ce.some(o=>(o.papers||[]).some(a=>at(a)===e||__pslug(at(a))===s)||'
                'at(o.src||"")===e||__pslug(at(o.src||""))===s)}'
                'function __pslug(x){',
                'paper exists helper')
        s = one(s,
                'te=ir()&&!D.length?wn:(0,R.jsx)(Fo,{store:e,go:l,title:q,',
                'te=(ir()||Ce.length>0)&&!D.length&&q==="Past paper"?wn:(0,R.jsx)(Fo,{store:e,go:l,title:q,',
                'paper not-found branch')
        changed.append('paper not-found')


    # B, second attempt: a bogus paper never loads a bank, so the existence test cannot
    # run on that route. The empty state was the lie ("there are no questions in this set
    # yet"), so the paper route now says the link is likely wrong, which is true either way.
    old_empty = 'subtitle:`${De(D.length,"question")} from ${q} \\xB7 marked as you go`,queue:D.map(F=>F.n)})}else if(h==="slice"'
    new_empty = 'subtitle:`${De(D.length,"question")} from ${q} \\xB7 marked as you go`,empty:"This address does not open a paper. Check the link, or open the past papers list from the home screen.",queue:D.map(F=>F.n)})}else if(h==="slice"'
    if 'This address does not open a paper' in s:
        print('paper empty message already honest')
    else:
        s = one(s, old_empty, new_empty, 'paper empty message')
        changed.append('paper empty message')

    if changed:
        open('main.js', 'w', encoding='utf-8').write(s)

    # C and D live in their own chunks
    live = live_graph()
    browse = next((f for f in sorted(live) if f.startswith('browse-')), None)
    corr = next((f for f in sorted(live) if f.startswith('corrections-')), None)
    if not browse or not corr:
        sys.exit(f'chunks not found: browse={browse} corrections={corr}')

    b = open(browse, encoding='utf-8').read()
    if '__sqParam' in b:
        print('search query already in the address')
    else:
        b = one(b, 'var __FQ="";',
                'var __FQ="";'
                'function __sqParam(){try{let m=/[?&]q=([^&]*)/.exec(location.hash||"");'
                'return m?decodeURIComponent(m[1].replace(/\\+/g," ")):""}catch(e){return ""}}'
                'function __sqWrite(v){try{let h=location.hash||"#/search";'
                'let base=h.split("?")[0];let q=String(v||"").trim();'
                'let next=q?base+"?q="+encodeURIComponent(q):base;'
                'if(next!==h)history.replaceState(null,"",next)}catch(e){}}',
                'search url helpers')
        b = one(b, 'function V({go:n,notes:r}){let[e,t]=(0,d.useState)("")',
                'function V({go:n,notes:r}){let[e,t]=(0,d.useState)(__sqParam())', 'search init from url')
        # keep the address in step as the box changes
        b = one(b, 'd.default.useEffect(()=>{let q=e.trim();if(i||c||q.length<2||__FQ===q)return;',
                'd.default.useEffect(()=>{__sqWrite(e)},[e]);'
                'd.default.useEffect(()=>{let q=e.trim();if(i||c||q.length<2||__FQ===q)return;',
                'search url sync')
        open(browse, 'w', encoding='utf-8').write(b)
        changed.append('search query in the address')

    c = open(corr, encoding='utf-8').read()
    if '__covPct' in c:
        print('coverage percentage already honest')
    else:
        c = one(c, 'let pct = total ? Math.round((100 * have) / total) : 0;',
                'let pct = total ? (have >= total ? 100 : Math.min(99, Math.floor((100 * have) / total))) : 0;',
                'coverage percentage')
        c = one(c, 'note: ` ${t.mcqWithoutExplanation || 0} multiple choice, ${t.writtenWithoutExplanation || 0} written`',
                'note: ` \\xB7 ${t.mcqWithoutExplanation || 0} multiple choice, ${t.writtenWithoutExplanation || 0} written`',
                'coverage note separator')
        open(corr, 'w', encoding='utf-8').write(c)
        changed.append('coverage line')

    print('changed:', ', '.join(changed) if changed else 'nothing')
    return 0


if __name__ == '__main__':
    sys.exit(main())
