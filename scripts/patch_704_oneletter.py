#!/usr/bin/env python3
"""build 704: the one-letter sentence is in the chunk the site actually loads.

Build 699 added the sentence to a browse chunk that the build had already renamed, so it
shipped in a file nothing imports: the code read right and the page showed nothing. This
puts it beside the search input, where a one-character query always renders it.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
REF = re.compile(r'\./([A-Za-z0-9_.-]+\.js)')

seen, todo = set(), ['main.js']
while todo:
    f = todo.pop()
    if f in seen or not os.path.exists(f):
        continue
    seen.add(f)
    for x in REF.findall(open(f, encoding='utf-8').read()):
        if x not in seen:
            todo.append(x)
browse = next((f for f in sorted(seen) if f.startswith('browse-')), None)
if browse is None:
    sys.exit('no live browse chunk')
s = open(browse, encoding='utf-8').read()
if 'One letter is not enough' in s:
    print('sentence already in the live chunk')
    sys.exit(0)
anchor = '"aria-label":"Search the lectures, slides and questions",autoComplete:"off"}),'
if s.count(anchor) != 1:
    sys.exit('input anchor: expected 1 occurrence, found %d' % s.count(anchor))
note = ('e.trim().length===1&&(0,a.jsx)("p",{className:"note",children:'
        '"One letter is not enough to search. Type at least two letters, or a whole word."}),')
open(browse, 'w', encoding='utf-8').write(s.replace(anchor, anchor + note))
print('sentence inserted beside the input in', browse)
