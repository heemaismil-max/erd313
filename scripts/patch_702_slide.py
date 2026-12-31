#!/usr/bin/env python3
"""build 702: the slide stage is a shaped placeholder while the image is on its way.

The stage used to be a flat grey box with only the zoom pill in it, and until the slide
arrived there was nothing to say a picture was coming. It now has the size of the slide
(372x279 at 390) and the same sweep the skeletons use, so the page does not jump when the
image lands. Slides are 71-170 KB of webp each, so on a slow link the wait is real.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

s = open('main.css', encoding='utf-8').read()
if 'button.slide-img' in s:
    print('slide placeholder already there')
else:
    old = ('.slide-img{display:block;width:100%;padding:0;border:1px solid var(--ds-hairline);'
           'border-radius:12px;overflow:hidden;background:var(--ds-muted);cursor:zoom-in;box-sizing:border-box}')
    new = ('.slide-img{display:block;width:100%;min-height:230px;padding:0;border:1px solid var(--ds-hairline);'
           'border-radius:12px;overflow:hidden;background:var(--ds-muted);'
           'background-image:linear-gradient(90deg,rgba(77,53,51,.06),rgba(77,53,51,.14),rgba(77,53,51,.06));'
           'background-size:200% 100%;animation:skel-sweep 3s ease-in-out infinite;cursor:zoom-in;box-sizing:border-box}')
    if s.count(old) != 1:
        sys.exit('slide stage rule: expected 1 occurrence, found %d' % s.count(old))
    s = s.replace(old, new)
    s = s.replace('.slide-img img{display:block;width:100%;height:auto}',
                  '.slide-img img{display:block;width:100%;height:auto;position:relative;z-index:1;background:var(--ds-bg1,#fff)}')
    s = s + 'button.slide-img{min-height:230px;aspect-ratio:4/3}\n'
    open('main.css', 'w', encoding='utf-8').write(s)
    print('slide stage placeholder added')
