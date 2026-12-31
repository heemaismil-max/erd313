#!/usr/bin/env python3
"""Move the six items the vocabulary screen proved belong to another deck.

Run with --apply to write. Before the move, every one of them was checked against the target
deck's own slide text, and two were checked against their own explanation, which already cited
the target lecture:

  R37 2472  primordial germ cells        -> E38 (E38 slides 2-3; the item's provenance says E38)
  R37 2735  corpora amylacea             -> R36 (R36 says corpora amylacea; R37 does not)
  L03 3055  chromophils of pars distalis -> L02 (the item cites Lecture 2 p.5 itself)
  L03 3057  components of pars nervosa   -> L02 (the item cites Lecture 2 p.6 itself)
  M59 3998  parvovirus genome            -> M60 (M60 slide 1: "ss linear DNA ... all DNA viruses
                                              are double-stranded except parvovirus")
  M59 4228  parvovirus genome            -> M60 (same)

Four of the six land beside a word-for-word twin already in the target deck. The bank labels the
later copy, one direction only, so the twin that was already there keeps no pointer and the moved
copy carries dupOf at the original. M59 3998 had no pointer at all and gets one here.
"""
import json
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

MOVES = [
    ('R37', '2472', 'E38'),
    ('R37', '2735', 'R36'),
    ('L03', '3055', 'L02'),
    ('L03', '3057', 'L02'),
    ('M59', '3998', 'M60'),
    ('M59', '4228', 'M60'),
]
# the moved copy points at the copy that was already in the target deck
TWIN = {('M59', '3998'): 'M60:1778'}


def main():
    apply = '--apply' in sys.argv
    files = {f[5:8]: f for f in glob.glob('data/[A-Z][0-9][0-9].csv')}
    bank = {lec: json.load(open(f, encoding='utf-8')) for lec, f in files.items()}
    moved = []
    for src, qid, dst in MOVES:
        found = [q for q in bank[src]['questions'] if q['n'] == qid]
        if not found:
            print('  MISSING', src, qid)
            continue
        q = found[0]
        bank[src]['questions'] = [x for x in bank[src]['questions'] if x['n'] != qid]
        q['p'] = dst
        bank[dst]['questions'].append(q)
        bank[dst]['questions'].sort(key=lambda x: int(x['n']))
        if (src, qid) in TWIN:
            q['dupOf'] = [TWIN[(src, qid)]]
        moved.append((src, qid, dst))
        print('  moved %s %s -> %s' % (src, qid, dst))
    # every pointer that named a moved item under its old lecture now names the new one
    n = 0
    for src, qid, dst in moved:
        old, new = '%s:%s' % (src, qid), '%s:%s' % (dst, qid)
        for lec, d in bank.items():
            for q in d['questions']:
                for k in ('dupOf', 'simOf'):
                    if k in q and isinstance(q[k], list) and old in q[k]:
                        q[k] = [new if x == old else x for x in q[k]]
                        n += 1
    print('moved %d, pointers rewritten %d' % (len(moved), n))
    if not apply:
        print('DRY RUN - nothing written')
        return
    for lec, d in bank.items():
        open(files[lec], 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False))
    print('WRITTEN')


if __name__ == '__main__':
    main()
