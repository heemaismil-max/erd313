#!/usr/bin/env python3
"""Build 691, part five: the skeleton goes where the wait actually is.

Clicking a lecture does not wait for question data; it waits for the route chunk
(Lecture-*.js, 274 kB). The Suspense fallback around the route is what the student
stares at for those seconds, so the skeleton belongs there, not inside the
questions tab where the bank has already arrived.

Also: the index.csv preload asked with crossorigin=anonymous while the app's own
fetch does not, so the two never matched and a cold visit downloaded the file
twice.

Replay: python3 scripts/patch_691_route.py
"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
log = []

def sub(path, old, new, name):
    text = open(path, encoding='utf-8').read()
    n = text.count(old)
    if n == 0 and new in text:
        log.append(name + ' (already applied)')
        return
    if n != 1:
        raise SystemExit(f'{name}: expected 1, found {n} in {path}')
    open(path, 'w', encoding='utf-8').write(text.replace(old, new))
    log.append(name)

SKEL = (
    '(0,R.jsxs)("div",{className:"skel skel-route","aria-busy":"true","aria-live":"polite",children:['
    '(0,R.jsx)("p",{className:"skel-note",children:"Opening this lecture\\u2026"}),'
    '(0,R.jsxs)("div",{className:"skel-card",children:['
    '(0,R.jsx)("span",{className:"skel-line skel-w40"}),(0,R.jsx)("span",{className:"skel-line skel-w90"}),'
    '(0,R.jsx)("span",{className:"skel-line skel-w75"}),(0,R.jsx)("div",{className:"skel-opts",children:'
    '[0,1,2,3].map(n=>(0,R.jsxs)("span",{className:"skel-opt",children:[(0,R.jsx)("i",{}),'
    '(0,R.jsx)("span",{className:"skel-line skel-w80"})]},n))})]})]})'
)
sub('main.js',
    '(0,R.jsx)("div",{className:"boot",children:(0,R.jsx)("p",{className:"boot-note",children:"Opening\\u2026"})})',
    SKEL, 'skeleton as the route fallback')

sub('index.html',
    '<link rel="preload" href="./data/index.csv" as="fetch" crossorigin="anonymous" />',
    '<link rel="preload" href="./data/index.csv" as="fetch" />',
    'index.csv preload matches the app fetch')

print('patched', len(log), log)
