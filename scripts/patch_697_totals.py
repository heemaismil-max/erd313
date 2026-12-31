#!/usr/bin/env python3
"""build 697: one set of totals, and a held count that explains itself.

The bank has three true numbers - 4,579 rows on disk, 4,575 questions (four rows are the
doctor's housekeeping notices, not questions), and 4,552 in practice once the 23 held
questions are out. The home header printed the practice number while the corrections page
printed the bank number, and the header said the 23 are held "because the site cannot mark
them", which is true for most of them and false for the ones held because the stem or the
figure cannot be read.

Now every surface prints the same two numbers in the same order - questions, then in
practice - and the reasons are given as reasons, not as one cause.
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


HOME_FACT = ('fact:`${H.length} lectures \\xB7 ${__bankCounts().entries} questions \\xB7 '
             '${__bankCounts().gradable||__bankCounts().entries} in practice`')

HOME_INTRO = ('intro:`Every lecture of the block, with its slides, its questions and its cards. '
              '${__bankCounts().incomplete||0} questions are held out of practice, each for its own '
              'reason - a stem or a figure the source does not give us whole, a key that is not '
              'settled, options that belong to another question, or a citation we cannot place. '
              'They stay in the record, and a held question you open says why it is held. '
              '${__bankCounts().mcq} multiple choice + ${__bankCounts().written} written. '
              'Tag a lecture as studied, reviewed or solved as you go.`')


def main():
    s = open('main.js', encoding='utf-8').read()
    changed = []

    old_fact = ('fact:`${H.length} lectures \\xB7 ${__bankCounts().gradable||__bankCounts().entries} '
                'questions (${__bankCounts().unique} unique \\xB7 ${__bankCounts().incomplete||0} held out)`')
    if '${__bankCounts().gradable||__bankCounts().entries} in practice`' in s:
        print('home fact already unified')
    else:
        s = one(s, old_fact, HOME_FACT, 'home fact')
        changed.append('home fact')

    old_intro = ('intro:`Every lecture of the block, with its slides, its questions and its cards. '
                 '${__bankCounts().incomplete||0} questions are held out of practice because the site cannot '
                 'mark them; they are kept in the record. ${__bankCounts().mcq} multiple choice'
                 '${__bankCounts().unmarkable?` (${__bankCounts().unmarkable} not gradable yet)`:""} '
                 '+ ${__bankCounts().written} written. Tag a lecture as studied, reviewed or solved as you go.`')
    if 'each for its own reason' in s:
        print('home intro already explains the reasons')
    else:
        s = one(s, old_intro, HOME_INTRO, 'home intro')
        changed.append('home intro')

    if changed:
        open('main.js', 'w', encoding='utf-8').write(s)

    # the corrections page prints the same two numbers, in the same order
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
    corr = next((f for f in sorted(seen) if f.startswith('corrections-')), None)
    if corr is None:
        sys.exit('no live corrections chunk')
    c = open(corr, encoding='utf-8').read()
    old = ('          `${entries} questions in all`,\n'
           '          c.unique ? ` (${c.unique} unique; ${c.repeats} repeated prompts, kept in every place they appeared)` : "",\n'
           '          `: ${mcq} multiple choice + ${written} written.`,')
    new = ('          `${entries} questions in all`,\n'
           '          c.unique ? ` (${c.unique} unique; ${c.repeats} repeated prompts, kept in every place they appeared)` : "",\n'
           '          ` \\xB7 ${c.gradable || entries} in practice: ${mcq} multiple choice + ${written} written.`,')
    if 'in practice: ${mcq}' in c:
        print('corrections line already unified')
    else:
        c = one(c, old, new, 'corrections line')
        c = one(c, 'note && (0, jsx.jsx)("span", { className: "cov-note", children: note }),',
                'note && (0, jsx.jsx)("span", { className: "cov-note", children: ` \\xB7 ${note}` }),',
                'coverage note separator')
        c = one(c, 'note: ` \\xB7 ${t.mcqWithoutExplanation || 0} multiple choice, ${t.writtenWithoutExplanation || 0} written`',
                'note: `${t.mcqWithoutExplanation || 0} multiple choice, ${t.writtenWithoutExplanation || 0} written`',
                'coverage note de-duplicate')
        open(corr, 'w', encoding='utf-8').write(c)
        changed.append('corrections line')

    print('changed:', ', '.join(changed) if changed else 'nothing')
    return 0


if __name__ == '__main__':
    sys.exit(main())
