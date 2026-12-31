#!/usr/bin/env python3
"""build 703: the seven readable L02 image slides are indexed, and a slide result names
the slide it is actually on.

L02 had nine slides with no text in data/L02.csv. Seven of them carry labels a student can
read off the image, so their labels are now in slideTexts (data side, then build_slides.py).
Two are left empty on purpose: slide 1 is decorative calligraphy with no words, and slide 43
is a closing "Thank You" - there is no text to index, and inventing some would put a wrong
citation behind a search hit.

Also: the search route numbered a slide hit by its position in the slides array rather than
by the slide's own number, which only shows up on a deck with gaps - L02, where slide 1 and
43 have no text. The label now uses the row's own number.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

TEXTS = {
    9: "Solid cords · glomeruli · follicles · fascicles · reticulum · Organization of cells in endocrine glands.",
    15: "Mammillary body · Hypothalamus · Optic chiasma · Infundibulum · Pars tuberalis · Pars intermedia · Pars distalis · Anterior pituitary (adenohypophysis) · Posterior pituitary (neurohypophysis)",
    24: "Pars distalis · Acidophil · Basophil · Chromophobe",
    28: "Pars distalis · basophils · acidophils · chromophobes · Herring body · Axon · Neurosecretory granules · Capillary",
    30: "Pars distalis · basophils · acidophils · chromophobes · pars intermedia · non-myelinated nerve fibers · pituicytes · Herring bodies · pars nervosa",
    32: "Cell bodies of neurosecretory neurons in hypothalamus · Releasing and inhibiting hormones · Posterior pituitary hormones · Superior hypophyseal artery · Hypophyseal portal venules and veins · Anterior lobe · Hormone-producing cells of anterior lobe · Hypophyseal vein · Posterior lobe · Inferior hypophyseal artery",
    37: "Slide 41 Pineal gland · Glial cells · Pinealocytes · Blood vessel",
}


def main():
    d = json.load(open('data/L02.csv', encoding='utf-8'))
    st = d['slideTexts']['L02']
    filled = []
    for n, text in TEXTS.items():
        i = n - 1
        if (st[i] or '').strip():
            continue
        st[i] = text
        filled.append(n)
    if filled:
        json.dump(d, open('data/L02.csv', 'w', encoding='utf-8'), ensure_ascii=False)
        print('filled slides:', filled)
    else:
        print('slide text already present')

    REF = re.compile(r'\./([A-Za-z0-9_.-]+\.js)')
    seen, todo = set(), ['main.js']
    while todo:
        f = todo.pop()
        if f in seen or not os.path.exists(f):
            continue
        seen.add(f)
        for x in REF.findall(open(f, encoding='utf-8').read()):
            if x not in seen:
                todo.append(x)
    browse = next((f for f in sorted(seen) if f.startswith('browse-')), None)
    if browse is None:
        sys.exit('no live browse chunk')
    b = open(browse, encoding='utf-8').read()
    if 'i.n!=null' in b:
        print('slide label already uses the slide number')
        return 0
    old_push = '.push({text:s.t})'
    old_label = 'label:`${g(t.num)}${t.title} \\xB7 slide ${s+1}`'
    new_label = 'label:`${g(t.num)}${t.title} \\xB7 slide ${i.n!=null?i.n:s+1}`'
    if b.count(old_push) != 1 or b.count(old_label) != 1:
        sys.exit('browse shapes: push=%d label=%d' % (b.count(old_push), b.count(old_label)))
    b = b.replace(old_push, '.push({text:s.t,n:s.n})').replace(old_label, new_label)
    open(browse, 'w', encoding='utf-8').write(b)
    print('slide label fixed in', browse)
    return 0


if __name__ == '__main__':
    sys.exit(main())
