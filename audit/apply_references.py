#!/usr/bin/env python3
"""Apply defect-1 (references read aloud) items from a defect list file.

Items look like:

### `L07` `sections[2].turns[5]` — delete|replace
- anchor: `sections[2].turns[5].text`
- exact: «...»
- keep: «...»   (or: nothing, the turn goes)

The file is refused whole if any `exact` does not match byte for byte.
Deletes are applied per lecture from the highest index down.
"""
import json, re, sys, os

def parse(path):
    txt = open(path, encoding='utf-8').read()
    items = []
    cur = None
    for line in txt.splitlines():
        m = re.match(r'^### `([A-Z0-9]+)` `sections\[(\d+)\]\.turns\[(\d+)\]` — (delete|replace)\s*$', line)
        if m:
            if cur: items.append(cur)
            cur = {'id': m.group(1), 's': int(m.group(2)), 't': int(m.group(3)), 'op': m.group(4)}
            continue
        if cur is None: continue
        m = re.match(r'^- exact: «(.*)»\s*$', line)
        if m: cur['exact'] = m.group(1); continue
        m = re.match(r'^- keep: «(.*)»\s*$', line)
        if m: cur['keep'] = m.group(1); continue
        if re.match(r'^- keep: nothing', line): cur['keep'] = None; continue
    if cur: items.append(cur)
    return items

def main():
    path = sys.argv[1]
    apply = '--apply' in sys.argv
    items = parse(path)
    by_id = {}
    for it in items:
        by_id.setdefault(it['id'], []).append(it)
    print(f"items: {len(items)} in {len(by_id)} lectures")
    total_del = sum(1 for i in items if i['op'] == 'delete')
    total_rep = sum(1 for i in items if i['op'] == 'replace')
    print(f"delete {total_del}, replace {total_rep}")
    bad = 0
    for lid, its in sorted(by_id.items()):
        p = f'data/explain/{lid}.json'
        d = json.load(open(p, encoding='utf-8'))
        problems = []
        for it in its:
            try:
                turn = d['sections'][it['s']]['turns'][it['t']]
            except Exception:
                problems.append(f"{lid} s{it['s']} t{it['t']}: no such turn"); continue
            if turn.get('text') != it.get('exact'):
                problems.append(f"{lid} s{it['s']} t{it['t']}: text mismatch")
        if problems:
            bad += len(problems)
            for x in problems: print("  REFUSED", x)
            continue
        if not apply:
            print(f"  {lid}: ok ({len(its)})")
            continue
        # deletes first, highest index first, so earlier indices stay valid
        dels = sorted([i for i in its if i['op'] == 'delete'], key=lambda i: (i['s'], i['t']), reverse=True)
        for it in dels:
            del d['sections'][it['s']]['turns'][it['t']]
        for it in its:
            if it['op'] == 'replace':
                d['sections'][it['s']]['turns'][it['t']]['text'] = it['keep']
        json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f"  {lid}: applied {len(its)}")
    print("problems:", bad)
    return 1 if bad else 0

sys.exit(main())
