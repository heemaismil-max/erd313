#!/usr/bin/env python3
"""build 701: an unknown set says the set does not exist, and a question id that is not
there says that instead of the held sentence.

  #/set/bogus/L01 used to render "SET · LECTURE 1 · 0 questions ... This lecture has no quiz
  or formative questions on the site yet", which is a false claim about a real lecture. An
  unknown set kind now gets the not-found page.
  #/l/L01?q=99999 and ?q=abc fell through to the first question with no word. They now use
  the same panel as a held question, with the true sentence: not in this lecture.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
REF = re.compile(r'\./([A-Za-z0-9_.-]+\.js)')


def one(text, old, new, what):
    if text.count(old) != 1:
        sys.exit(f'{what}: expected 1 occurrence, found {text.count(old)}')
    return text.replace(old, new)


def main():
    s = open('main.js', encoding='utf-8').read()
    known = '["gd","GD","course","quiz","formative","exam"].includes(s[1])'
    if known in s:
        print('set kind already checked')
    else:
        old = ('te=q?(0,R.jsx)(Fo,{store:e,go:l,title:`${gl[((_l=D[0])==null?void 0:_l.src)||""]||"Set"}')
        new = ('te=q&&' + known + '?(0,R.jsx)(Fo,{store:e,go:l,title:`${gl[((_l=D[0])==null?void 0:_l.src)||""]||"Set"}')
        s = one(s, old, new, 'set kind')
        open('main.js', 'w', encoding='utf-8').write(s)
        print('unknown set kind now not found')

    seen, todo = set(), ['main.js']
    while todo:
        f = todo.pop()
        if f in seen or not os.path.exists(f):
            continue
        seen.add(f)
        for d in REF.findall(open(f, encoding='utf-8').read()):
            if d not in seen:
                todo.append(d)
    lect = next((f for f in sorted(seen) if f.startswith('Lecture-')), None)
    if lect is None:
        sys.exit('no live lecture chunk')
    t = open(lect, encoding='utf-8').read()
    if 'is not in this lecture. ' in t:
        print('missing-question wording already there')
        return 0
    old = ("  var w = __heldWhyText(q);\n"
           "  return 'Question ' + id + ' is held out of practice' + (w ? ': ' + w : '.') +\n"
           "    ' The first question is shown instead: pick another one below, or dismiss this to carry on from here.';")
    new = ("  if (!q) {\n"
           "    return (isFinite(Number(id)) ? 'Question ' + id : 'That question') + ' is not in this lecture. ' +\n"
           "      'The first question is shown instead: pick another one below, or dismiss this to carry on from here.';\n"
           "  }\n"
           "  var w = __heldWhyText(q);\n"
           "  return 'Question ' + id + ' is held out of practice' + (w ? ': ' + w : '.') +\n"
           "    ' The first question is shown instead: pick another one below, or dismiss this to carry on from here.';")
    t = one(t, old, new, 'missing-question wording')
    open(lect, 'w', encoding='utf-8').write(t)
    print('missing-question wording added in', lect)
    return 0


if __name__ == '__main__':
    sys.exit(main())
