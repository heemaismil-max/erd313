#!/usr/bin/env python3
"""build 698: every group head shows progress, not a total in one row and a count in another.

The quizzes head read "Quizzes & formative 1 of 1190" while the others read a plain count
("Practice 1297", "Pathology 124"). The progress form is the one a student can use - it says
how big the set is and how far they are - so every head uses it, including at zero.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
s = open('main.js', encoding='utf-8').read()
old = '(0,g.jsx)("span",{className:"src-count",children:k>0?`${k} of ${v.total}`:v.total})'
new = '(0,g.jsx)("span",{className:"src-count",children:`${k} of ${v.total}`})'
if 'children:`${k} of ${v.total}`' in s:
    print('group heads already consistent')
elif s.count(old) == 1:
    open('main.js', 'w', encoding='utf-8').write(s.replace(old, new))
    print('group heads unified')
else:
    sys.exit('group head: expected exactly 1 occurrence, found %d' % s.count(old))
