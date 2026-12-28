#!/usr/bin/env python3
"""Build data/slides.csv, the slide text the search route reads on a fresh open.

    python3 scripts/build_slides.py
"""
import glob, gzip, json, os
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
out = []
for f in sorted(glob.glob(os.path.join(DATA, '*.csv'))):
    stem = os.path.basename(f)[:-4]
    if stem in ('index', 'slim', 'slimtext', 'slides'):
        continue
    d = json.load(open(f, encoding='utf-8'))
    for i, t in enumerate((d.get('slideTexts') or {}).get(stem) or [], 1):
        t = ' '.join(str(t).split())
        if t:
            out.append({'l': stem, 'n': i, 't': t})
blob = json.dumps({'slides': out}, ensure_ascii=False, separators=(',', ':'))
open(os.path.join(DATA, 'slides.csv'), 'w', encoding='utf-8').write(blob)
print('slides: %d, %d KB raw, %d KB gzipped' % (len(out), len(blob.encode()) // 1024, len(gzip.compress(blob.encode())) // 1024))
