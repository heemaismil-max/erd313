#!/usr/bin/env python3
"""build 695: three router facts a student can hit, answered truthfully.

  1. #/s/anatomy and #/s/ANATOMY said "Not a subject here" while #/s/Anatomy
     worked: the lookup was exact-case. It now trims and ignores case.
  2. #/paper/Mid%202021 dead-ended while #/paper/mid-2021 worked. The paper lookup
     now accepts the label written out as well as its slug.
  3. /corrections and /cram kept the generic document title while every other
     route named itself. They are in the title map now.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def one(text, old, new, what):
    n = text.count(old)
    if n != 1:
        sys.exit(f'{what}: expected exactly 1 occurrence, found {n}')
    return text.replace(old, new)


def main():
    s = open('main.js', encoding='utf-8').read()
    changed = []

    # 1. subject lookup: trim and ignore case
    old = 'c=h==="s"&&s[1]?H.filter(A=>A.subject===ht(s[1])).map(A=>A.id):null'
    new = 'c=h==="s"&&s[1]?H.filter(A=>String(A.subject||"").trim().toLowerCase()===ht(s[1]).trim().toLowerCase()).map(A=>A.id):null'
    if 'String(A.subject||"").trim().toLowerCase()' in s:
        print('subject lookup already case-insensitive')
    else:
        s = one(s, old, new, 'subject lookup')
        changed.append('subject lookup')

    # 2. paper label as well as slug
    old = 'function kf(e){let n=Ce.filter(o=>!o.incomplete&&((o.papers||[]).some(a=>at(a)===e)||at(o.src||"")===e))'
    new = ('function __pslug(x){return String(x||"").toLowerCase().replace(/[^a-z0-9\\u0600-\\u06ff]+/g,"-").replace(/^-|-$/g,"")}'
           'function kf(e){let __e=__pslug(e),n=Ce.filter(o=>!o.incomplete&&((o.papers||[]).some(a=>at(a)===e||__pslug(at(a))===__e)||at(o.src||"")===e||__pslug(at(o.src||""))===__e))')
    if '__pslug' in s:
        print('paper lookup already accepts the name')
    else:
        s = one(s, old, new, 'paper lookup')
        changed.append('paper lookup')


    # 1b. the subject page itself filtered exactly, so a lower-case route that the
    #     router accepted still rendered "0 lectures". Canonicalise the subject at
    #     the route and filter by the canonical name inside the page.
    if '__canonSub' in s:
        print('subject page already canonicalised')
    else:
        s = one(s, 'te=(0,R.jsx)(Zp,{subject:ht(s[1]),store:e,go:l})',
                'te=(0,R.jsx)(Zp,{subject:__canonSub(ht(s[1])),store:e,go:l})', 'Zp call')
        s = one(s, 'function Zp({subject:e,store:t,go:n}){',
                'function __canonSub(x){let t=String(x||"").trim().toLowerCase();'
                'let m=H.find(f=>String(f.subject||"").trim().toLowerCase()===t);return m?m.subject:x}'
                'function Zp({subject:e,store:t,go:n}){', 'canon helper')
        s = one(s, 'let r=H.filter(f=>f.subject===e)',
                'let r=H.filter(f=>String(f.subject||"").trim().toLowerCase()===String(e||"").trim().toLowerCase())',
                'Zp filter')
        changed.append('subject page canonical')

    # 2b. the paper's own label in the subtitle, for the name form as well as the slug
    old_label = ('q=((Tl=Ce.find(F=>at(F.src||"")===A))==null?void 0:Tl.src)||'
                 'Ce.map(F=>pi(F).find(he=>at(he)===A)).find(Boolean)||"Past paper"')
    new_label = ('q=((Tl=Ce.find(F=>at(F.src||"")===A||__pslug(at(F.src||""))===__pslug(A)))==null?void 0:Tl.src)||'
                 'Ce.map(F=>pi(F).find(he=>at(he)===A||__pslug(at(he))===__pslug(A))).find(Boolean)||"Past paper"')
    if '__pslug(at(F.src||""))===__pslug(A)' in s:
        print('paper subtitle already slug-aware')
    else:
        s = one(s, old_label, new_label, 'paper subtitle')
        changed.append('paper subtitle')


    # 3b. the document title used the raw route segment ("anatomy \xB7 ERD 313") while the
    #     page itself said Anatomy. The title now uses the canonical subject too.
    old_title = 'else if(h==="s"&&s[1])F=`${ht(s[1])} \\xB7 ERD 313`'
    new_title = 'else if(h==="s"&&s[1])F=`${__canonSub(ht(s[1]))} \\xB7 ERD 313`'
    if '__canonSub(ht(s[1]))} \\xB7 ERD 313' in s:
        print('subject title already canonical')
    else:
        s = one(s, old_title, new_title, 'subject title')
        changed.append('subject title')

    # 3. titles for corrections and cram
    old = 'exam:"Custom exam",save:"Saved lecture"}'
    new = 'exam:"Custom exam",save:"Saved lecture",corrections:"Corrections and the doctor\'s notes",cram:"Cram"}'
    if 'corrections:"Corrections and the doctor' in s:
        print('titles already include corrections and cram')
    else:
        s = one(s, old, new, 'title map')
        changed.append('title map')

    if changed:
        open('main.js', 'w', encoding='utf-8').write(s)
    print('changed:', ', '.join(changed) if changed else 'nothing')
    return 0


if __name__ == '__main__':
    sys.exit(main())
