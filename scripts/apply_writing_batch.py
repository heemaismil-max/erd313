#!/usr/bin/env python3
"""Apply a reviewer-final writing batch to data/<ID>.csv, with citation normalisation.

A batch is {lecture: {question id: {field: value}}}, the shape the reviewers return.
Every batch goes through this script so the whole bank lands in one citation voice,
whichever reviewer wrote it:

  * "Handout: slide 5 of 14"        -> "Slide 5 of 14"   (leading Handout: stripped)
  * "Handout p.6"  (own lecture)    -> "Slide 6 of 14"
  * "... slide 6"  (own lecture)    -> "... slide 6 of 14"
  * a line that names another lecture is left as the reviewer wrote it: its page
    count belongs to that deck, not this one, and this script must never append
    this deck's count to it.
  * the item's own lecture number is dropped ("the Lecture 30 deck" -> "the deck")
  * a line that opens with a citation is capitalised, so every citation line reads
    the same way across all 576 items.

Usage:
    python3 scripts/apply_writing_batch.py BATCH.json            # dry run
    python3 scripts/apply_writing_batch.py BATCH.json --apply    # write the files
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
os.chdir(ROOT)

import datamodel as dm  # noqa: E402

XREF = re.compile(r'(?i)\b(?:lecture|lec\.?)\s*(\d{1,3})\b')
OWN = re.compile(r'(?i)\b(?:lecture|lec\.?)\s*(\d{1,3})\b')


def displayed_map():
    """id -> the number the site displays, read off the app bundle."""
    s = open(os.path.join(ROOT, 'chunk-3HXJ6VQA.js'), encoding='utf-8').read()
    disp = {}
    for m in re.finditer(r'id:"([A-Z]\d\d)"[^}]*?num:"(\d+)"', s):
        disp.setdefault(m.group(1), int(m.group(2)))
    return disp


def load_decks():
    idx = json.load(open(os.path.join(ROOT, 'data', 'index.csv'), encoding='utf-8'))['lectures']
    return {k: int(v['slides']) for k, v in idx.items()}


def norm_line(lec, line, deck, disp):
    if not isinstance(line, str):
        return line
    L = re.sub(r'(?i)^\s*handout\s*:\s*', '', line)          # reviewer prefix
    L = re.sub(r'\s{2,}', ' ', L).strip()
    own = {lec, str(disp.get(lec, ''))}
    # the item's own deck is cited by slide position, with no lecture number
    L = re.sub(OWN, lambda m: '' if m.group(1) in own or m.group(1).lstrip('0') in own else m.group(0), L)
    L = re.sub(r'\s{2,}', ' ', L).strip()
    L = re.sub(r'(?i)^[,;:\-\u2013]\s*', '', L)
    # a line that cites another deck keeps that deck's numbers as the reviewer wrote
    # them: its page count is not this deck's, and this script must never invent one.
    other = [m.group(1) for m in XREF.finditer(L) if m.group(1) not in own and m.group(1).lstrip('0') not in own]
    if not other:
        M = deck.get(lec) or 0

        def hrepl(m):
            a, b = m.group(1), m.group(2)
            return 'slide %s-%s of %d' % (a, b, M) if b else 'slide %s of %d' % (a, M)

        L = re.sub(r'(?i)\bhandout\s*pp?\.?\s*(\d+)(?:\s*[-\u2013]\s*(\d+))?\s*(?:,\s*)?', hrepl, L)
        L = re.sub(r'(?i)\bslides?\s*(\d+)(?:\s*[-\u2013]\s*(\d+))?\s*(?![\d])\s*$',
                   lambda m: ('slide %s-%s of %d' % (m.group(1), m.group(2), M)) if m.group(2)
                   else ('slide %s of %d' % (m.group(1), M)), L)
        L = re.sub(r'(?i)\bhandout:?\s*lecture\s*\d+\s*\([^)]*\)\s*,?\s*', '', L)
    L = re.sub(r'\s{2,}', ' ', L).strip()
    L = re.sub(r'\s+([,.;])', r'\1', L)
    if re.match(r'slide\s+\d', L):
        L = 'Slide' + L[5:]
    return L


def norm_cites(lec, lines, deck, disp):
    return [norm_line(lec, x, deck, disp) for x in lines]


MARK = 'official key exists for this paper'


def keep_own_key_line(q, before):
    """A batch replaces the whole details list. An item that carried the no-official-key
    line keeps it: the reviewer rewrote the teaching, not the site's standing disclosure.
    Put it back where the rule says - after the teaching, before the citation."""
    if not any(isinstance(x, str) and MARK in x for x in (before or [])):
        return
    det = q.get('details') or []
    if any(isinstance(x, str) and MARK in x for x in det):
        return
    line = next((x for x in before if isinstance(x, str) and MARK in x), None)
    pos = len(det)
    for i, x in enumerate(det):
        if isinstance(x, str) and re.match(r'^(Slide|Slides)\s+\d', x):
            pos = i
            break
    det.insert(pos, line)
    q['details'] = det


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    apply = '--apply' in sys.argv
    if not args:
        sys.exit(__doc__)
    path = args[0]
    patch = json.load(open(path, encoding='utf-8'))
    # a reviewer's correction file wraps the same map under "items" and adds the
    # verdict, the question and the correction note beside it; only fields the data
    # model owns are applied
    if 'items' in patch and isinstance(patch['items'], dict):
        KEEP = {'details', 'ar', 'o', 'c', 'prompt', 'correction', 'name'}
        patch = {L: {q: {k: v for k, v in f.items() if k in KEEP}
                     for q, f in items.items()} for L, items in patch['items'].items()}
    bank = dm.load()
    deck = load_decks()
    disp = displayed_map()
    applied, skipped, cites = 0, [], 0
    for lec, items in patch.items():
        if lec not in bank:
            skipped.append((lec, '*', 'no such lecture'))
            continue
        qs = {q['n']: q for q in bank[lec].get('questions') or []}
        for n, fields in items.items():
            q = qs.get(str(n))
            if q is None:
                skipped.append((lec, n, 'question not in this lecture'))
                continue
            before = list(q.get('details') or [])
            for k, v in fields.items():
                if k == 'details' and isinstance(v, list):
                    v2 = norm_cites(lec, v, deck, disp)
                    if v2 != v:
                        cites += 1
                    q[k] = v2
                else:
                    q[k] = v
            keep_own_key_line(q, before)
            applied += 1
    print('applied %d items in %d lectures; %d had a citation line rewritten; skipped %d'
          % (applied, len([k for k in patch if k in bank]), cites, len(skipped)))
    for s in skipped[:20]:
        print('  skip', s)
    if not apply:
        print('DRY RUN - nothing written. Re-run with --apply.')
        return
    for lec in patch:
        if lec in bank:
            open(os.path.join('data', lec + '.csv'), 'w', encoding='utf-8').write(
                json.dumps(bank[lec], ensure_ascii=False))
    print('WRITTEN')


if __name__ == '__main__':
    main()
