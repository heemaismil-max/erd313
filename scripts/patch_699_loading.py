#!/usr/bin/env python3
"""build 699: the two loading states get a shape, and one letter gets an answer.

The question bank and the search page said their piece in a single line of text - no
spinner, no bar, nothing in the DOM a student could read as "still working". Both now
carry the same skeleton card the lecture route uses, so a slow load looks like the site
working rather than the site stuck.

Search also returns nothing at all for a one-character query: no results, no message.
It now says one letter is not enough.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

SKEL = ('(0,{x}.jsx)("div",{{className:"skel skel-route","aria-hidden":"true",style:{{width:"100%",alignSelf:"stretch"}},children:'
        '(0,{x}.jsxs)("div",{{className:"skel-card",children:['
        '(0,{x}.jsx)("span",{{className:"skel-line skel-w40"}}),'
        '(0,{x}.jsx)("span",{{className:"skel-line skel-w90"}}),'
        '(0,{x}.jsx)("span",{{className:"skel-line skel-w75"}}),'
        '(0,{x}.jsxs)("div",{{className:"skel-opts",children:[0,1,2,3].map(A=>'
        '(0,{x}.jsxs)("span",{{className:"skel-opt",children:[(0,{x}.jsx)("i",{{}}),'
        '(0,{x}.jsx)("span",{{className:"skel-line skel-w75"}})]}},A))}})}})}})')


def one(text, old, new, what):
    n = text.count(old)
    if n != 1:
        sys.exit(f'{what}: expected exactly 1 occurrence, found {n}')
    return text.replace(old, new)


def main():
    changed = []
    s = open('main.js', encoding='utf-8').read()
    note = ('(0,R.jsx)("p",{className:"boot-note",children:x&&x.total>1?'
            '`Loading the block\\u2026 ${x.done} of ${x.total}`:"Opening the question bank\\u2026"}),')
    if 'className:"skel skel-route","aria-hidden":"true"' in s:
        print('bank skeleton already there')
    else:
        s = one(s, note, note + SKEL.format(x='R'), 'bank skeleton')
        changed.append('bank skeleton')
        open('main.js', 'w', encoding='utf-8').write(s)

    REF = re.compile(r'\./([A-Za-z0-9_.-]+\.js)')
    seen, todo = set(), ['main.js']
    while todo:
        f = todo.pop()
        if f in seen or not os.path.exists(f):
            continue
        seen.add(f)
        for d in REF.findall(open(f, encoding='utf-8').read()):
            if d not in seen:
                todo.append(d)
    browse = next((f for f in sorted(seen) if f.startswith('browse-')), None)
    if browse is None:
        sys.exit('no live browse chunk')
    b = open(browse, encoding='utf-8').read()
    if 'One letter is not enough' not in b:
        old = ('e.trim().length>1&&f.length===0&&!c&&(0,a.jsx)("p",{className:"note",children:'
               '"Nothing matched. Try a shorter word, or one word instead of a phrase."})')
        new = ('e.trim().length===1&&(0,a.jsx)("p",{className:"note",children:'
               '"One letter is not enough to search. Type at least two letters, or a whole word."}),' + old)
        b = one(b, old, new, 'single-char note')
        changed.append('single-char note')
    if 'skel-line' not in b:
        old2 = '(0,a.jsx)("p",{className:"note",children:"Reading the questions\\u2026"})'
        new2 = ('(0,a.jsxs)("div",{children:[(0,a.jsx)("p",{className:"note",children:"Reading the questions\\u2026"}),'
                + SKEL.format(x='a') + ']})')
        b = one(b, old2, new2, 'search skeleton')
        changed.append('search skeleton')
    open(browse, 'w', encoding='utf-8').write(b)
    print('changed:', ', '.join(changed) if changed else 'nothing')
    return 0


if __name__ == '__main__':
    sys.exit(main())
