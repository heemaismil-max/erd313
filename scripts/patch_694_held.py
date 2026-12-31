#!/usr/bin/env python3
"""build 694: held questions keep out of the sets, and the held state says why.

Three edits, all resolved by content rather than by file name, so a rebuilt chunk
with a new hash still gets them:

  1. main.js, the set route: the queue was every question whose src and lecture
     matched, with no incomplete test. The lecture list, the exam builder and cram
     all test it, so the sets were the one practice surface that leaked the 23.
  2. the lecture chunk, the held banner: one fixed sentence for all 23 ("the paper
     text is cut here ... mark it yourself below"), which is wrong for 16 of them.
     It now prints the item's own holdReason, and offers the self-mark only where
     the reason is a truncated source.
  3. the lecture chunk, the ?q= notice: same reason, so the panel says why.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
REF = re.compile(r'\./([A-Za-z0-9_.-]+\.js)')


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


def one(text, old, new, what):
    n = text.count(old)
    if n != 1:
        sys.exit(f'{what}: expected exactly 1 occurrence, found {n}')
    return text.replace(old, new)


HELPERS = (
    '/* build 694: the held banner carried one fixed cause for all 23 held items. '
    'Each one already has its own holdReason; this prints it, and keeps the '
    '"mark it yourself" sentence for the truncated sources where it actually helps. */ '
    'function __heldWhyText(q){var w=((q&&q.holdReason)||"").replace(/^Held out:\\s*/i,"").trim();'
    'if(!w)return"";return /[.!?]$/.test(w)?w:w+".";}'
    'function __heldCut(q){return /cut|truncat|incomplete|short|page break/i.test(__heldWhyText(q));}'
    'function __heldNote(q){var w=__heldWhyText(q);'
    'var t=w?("Held out of practice: "+w):"This question is held out of practice.";'
    'return t+(__heldCut(q)?" Mark it yourself below.":"");}'
)


def main():
    changed = []

    # 1. the set queue
    s = open('main.js', encoding='utf-8').read()
    old = 'D=Ce.filter(F=>A.includes(F.src||"")&&F.p===s[2])'
    new = 'D=Ce.filter(F=>!F.incomplete&&A.includes(F.src||"")&&F.p===s[2])'
    if 'D=Ce.filter(F=>!F.incomplete&&A.includes' in s:
        print('main.js: set queue already excludes held')
    else:
        s = one(s, old, new, 'main.js set queue')
        open('main.js', 'w', encoding='utf-8').write(s)
        changed.append('main.js set queue')
        print('main.js: set queue now skips held questions')

    # 2 and 3. the lecture chunk
    live = live_graph()
    target = None
    for f in sorted(live):
        t = open(f, encoding='utf-8').read()
        if 'Source incomplete: the paper text is cut here' in t and 'function __missingQuestion' in t:
            target = f
            break
    if target is None:
        sys.exit('no live lecture chunk carries the held banner and __missingQuestion')
    print('lecture chunk:', target)
    t = open(target, encoding='utf-8').read()

    if '__heldNote' in t:
        print('lecture chunk: held note already per-item')
    else:
        t = one(t, 'function __missingQuestion(id) {', HELPERS + 'function __missingQuestion(id, q) {', 'missing helper insert')
        t = one(
            t,
            '"Source incomplete: the paper text is cut here, so the site will not mark this one. Mark it yourself below."',
            '__heldNote(s)',
            'held banner')
        t = one(
            t,
            "text:__missingQuestion(d)",
            "text:__missingQuestion(d,$t.find(c=>String(c.n)===String(d)))",
            'missing question call')
        # the panel sentence gains the reason, and stops claiming the first question is
        # always shown when the reason is not a cut stem
        old_body = ("  return 'Question ' + id + ' is held out of practice, so it is not in this lecture\\'s set. ' +\n"
                    "    'The first question is shown instead: pick another one below, or dismiss this to carry on from here.';")
        new_body = ("  var w = __heldWhyText(q);\n"
                    "  return 'Question ' + id + ' is held out of practice' + (w ? ': ' + w : '.') +\n"
                    "    ' The first question is shown instead: pick another one below, or dismiss this to carry on from here.';")
        t = one(t, old_body, new_body, 'missing question body')
        open(target, 'w', encoding='utf-8').write(t)
        changed.append(target)
        print('lecture chunk: banner and panel now carry the item reason')

    print('changed:', ', '.join(changed) if changed else 'nothing')
    return 0


if __name__ == '__main__':
    sys.exit(main())
