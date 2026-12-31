#!/usr/bin/env python3
"""Move the six items the user approved on 31 Dec: R42->R41, R51->R40, L29->L28.

Each was checked against the target deck's own slide text before the move:
  R42 1736, 2779  cervix lining      -> R41 (R41 slide 7 endocervical mucosa, slide 8 continuation)
  R51 592         ovum viability     -> R40 (R40 slide 7 "viable for a maximum of 24 hours")
  L29 3051        incretins GIP/GLP-1-> L28 (L28 slide 5)
  L29 3052        insulin on protein -> L28 (L28 slide 4)
  L29 3053        insulin on fat     -> L28 (L28 slide 4)

Run with --apply to write.
"""
import json, glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

MOVES = [
    ('R42', '1736', 'R41'),
    ('R42', '2779', 'R41'),
    ('R51', '592',  'R40'),
    ('L29', '3051', 'L28'),
    ('L29', '3052', 'L28'),
    ('L29', '3053', 'L28'),
]


def main():
    apply = '--apply' in sys.argv
    files = {f[5:8]: f for f in glob.glob('data/[A-Z][0-9][0-9].csv')}
    bank = {lec: json.load(open(f, encoding='utf-8')) for lec, f in files.items()}
    before = {lec: len(d['questions']) for lec, d in bank.items()}
    total_before = sum(before.values())
    ids_before = sorted(q['n'] for d in bank.values() for q in d['questions'])
    # twins already in the target deck (same prompt) would be a review problem, report them
    for src, qid, dst in MOVES:
        q = [x for x in bank[src]['questions'] if x['n'] == qid]
        if not q:
            print('  MISSING', src, qid); continue
        p = q[0]['prompt'].strip().lower()
        twins = [x['n'] for x in bank[dst]['questions'] if x['prompt'].strip().lower() == p]
        print('  %s %s -> %s   prompt twins in target: %s' % (src, qid, dst, twins or 'none'))
    ptr = []
    for lec, d in bank.items():
        for q in d['questions']:
            for k in ('dupOf', 'simOf'):
                for ref in (q.get(k) or []):
                    s, n = ref.split(':')[:2]
                    if (s, n) in [(a, b) for a, b, _ in MOVES]:
                        ptr.append((lec, q['n'], k, ref))
    print('  pointers naming a moved item:', ptr or 'none')
    if not apply:
        print('DRY RUN - nothing written'); return
    for src, qid, dst in MOVES:
        q = [x for x in bank[src]['questions'] if x['n'] == qid]
        if not q:
            continue
        bank[src]['questions'] = [x for x in bank[src]['questions'] if x['n'] != qid]
        item = q[0]
        item['p'] = dst
        bank[dst]['questions'].append(item)
        bank[dst]['questions'].sort(key=lambda x: int(x['n']))
        print('  moved %s %s -> %s' % (src, qid, dst))
    for lec, d in bank.items():
        for q in d['questions']:
            for k in ('dupOf', 'simOf'):
                if isinstance(q.get(k), list):
                    q[k] = ['%s:%s' % (dst, r.split(':')[1]) if (r.split(':')[0], r.split(':')[1]) in [(a, b) for a, b, _ in MOVES] else r for r in q[k]]
    for lec, d in bank.items():
        open(files[lec], 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False))
    after = {lec: len(d['questions']) for lec, d in bank.items()}
    ids_after = sorted(q['n'] for d in bank.values() for q in d['questions'])
    print('total before %d after %d' % (total_before, sum(after.values())))
    print('id multiset identical:', ids_before == ids_after)
    for lec in sorted(set(list(before) + list(after))):
        if before.get(lec) != after.get(lec):
            print('  %s %d -> %d' % (lec, before.get(lec), after.get(lec)))
    print('WRITTEN')


if __name__ == '__main__':
    main()
