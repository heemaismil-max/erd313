#!/usr/bin/env python3
"""build 700: the dead paper link gives one answer, warm or cold.

Build 696 made the paper route honest, but it answered two ways: a cold direct visit showed
the empty-set sentence, and a visit with the bank already loaded showed the not-found page.
One route cannot give a student two answers. The route now decides from the paper labels in
data/index.csv, which it fetches anyway, so the sentence is the same either way, and a paper
that really has no questions still says so.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

s = open('main.js', encoding='utf-8').read()
branch_old = 'te=(ir()||Ce.length>0)&&!D.length&&q==="Past paper"?wn:(0,R.jsx)(Fo,{store:e,go:l,title:q,'
branch_new = 'te=(0,R.jsx)(Fo,{store:e,go:l,title:q,'
empty_old = 'empty:"This address does not open a paper. Check the link, or open the past papers list from the home screen."'
empty_new = ('empty:(Jt()&&Object.keys(Jt().byPaper||{}).some(x=>__pslug(x)===__pslug(A)))'
             '?"There are no questions in this set on the site yet."'
             ':"This address does not open a paper. Check the link, or open the past papers list from the home screen."')

if 'Jt().byPaper' in s:
    print('paper route already decides from the index')
else:
    if s.count(branch_old) != 1:
        sys.exit('paper branch: expected 1 occurrence, found %d' % s.count(branch_old))
    if s.count(empty_old) != 1:
        sys.exit('paper empty: expected 1 occurrence, found %d' % s.count(empty_old))
    s = s.replace(branch_old, branch_new).replace(empty_old, empty_new)
    open('main.js', 'w', encoding='utf-8').write(s)
    print('paper route unified on the index')
