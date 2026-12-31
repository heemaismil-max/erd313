#!/usr/bin/env python3
"""Build 693: the critical stylesheet as a file, not a hand edit.

The inline block in index.html is the only styling that exists before main.css
lands, so it is the thing that decides what a student sees while the page loads
and what they see if the stylesheet never arrives. It kept being edited by hand
in the sandbox and twice failed to reach a build. It now lives here, in one
ordered string, and this script writes it: run it on any tree and the block is
exactly this, or it is already exactly this and nothing changes.

Order matters and is the order below: base, links, skip link, the boot screen and
its cue, the skeleton, the reload button, the footer, then reduced motion and the
dark palette last so they win.

Replay: python3 scripts/patch_693_critical.py
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

CRITICAL = (
    'html{color:#4d3533;background:#fdfcfb}'
    'body{margin:0;-webkit-text-size-adjust:100%;font-family:system-ui,-apple-system,"Segoe UI",sans-serif}'
    'a{color:#4d3533;text-decoration:none}'
    '.skip{position:fixed;inset-inline-start:8px;top:8px;z-index:60;padding:10px 14px;border-radius:10px;'
    'background:#35705f;color:#fff;font-size:1rem;text-decoration:none;transform:translateY(-300%);'
    'opacity:0;pointer-events:none}'
    '.skip:focus{transform:none;opacity:1;pointer-events:auto}'
    '.boot{min-height:60vh;display:flex;flex-direction:column;align-items:center;justify-content:center;'
    'gap:6px;text-align:center;padding:24px}'
    '.boot-title{font-family:Georgia,"Times New Roman",serif;font-size:1.5rem;margin:0;color:#4d3533}'
    '.boot-note{margin:0;font-size:.875rem;color:rgba(77,53,51,.7)}'
    '.boot-static{margin:0;padding:22px 18px;font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;'
    'color:#3d4a46}'
    '.boot-wait{display:flex;flex-direction:column;align-items:center;gap:14px;padding:26px 18px 22px;'
    'text-align:center}'
    '.boot-wait .boot-static{padding:0}'
    '.boot-spin{width:26px;height:26px;border-radius:50%;border:3px solid rgba(61,74,70,.18);'
    'border-top-color:#3d4a46;animation:boot-turn .9s linear infinite}'
    '@keyframes boot-turn{to{transform:rotate(360deg)}}'
    '.boot-bar{width:min(220px,60vw);height:3px;border-radius:2px;background:rgba(77,53,51,.14);'
    'overflow:hidden;margin:12px auto 0}'
    '.boot-bar i{display:block;height:100%;width:38%;border-radius:2px;background:#35705f;'
    'animation:boot-slide 1.15s ease-in-out infinite}'
    '@keyframes boot-slide{0%{transform:translateX(-110%)}100%{transform:translateX(270%)}}'
    '.skel{margin:14px 0 0}'
    '.skel-note{margin:0 0 10px;font-size:.8125rem;color:rgba(77,53,51,.5)}'
    '.skel-card{border:1px solid rgba(77,53,51,.1);border-radius:14px;padding:16px 15px;background:#fff}'
    '.skel-line{display:block;height:12px;border-radius:6px;margin:0 0 10px;'
    'background:linear-gradient(90deg,rgba(77,53,51,.07),rgba(77,53,51,.16),rgba(77,53,51,.07));'
    'background-size:200% 100%;animation:skel-sweep 1.4s ease-in-out infinite}'
    '.skel-w40{width:40%}.skel-w75{width:75%}.skel-w80{width:80%}.skel-w90{width:90%}'
    '.skel-opts{display:flex;flex-direction:column;gap:10px;margin-top:14px}'
    '.skel-opt{display:flex;align-items:center;gap:10px}'
    '.skel-opt i{flex:none;width:22px;height:22px;border-radius:50%;background:rgba(77,53,51,.1)}'
    '@keyframes skel-sweep{0%{background-position:120% 0}100%{background-position:-20% 0}}'
    '.skel-route{max-width:34rem;margin:0 auto;padding:22px 18px}'
    '.boot-reload{margin:16px 0 0;font:inherit;font-size:.9375rem;padding:10px 20px;border-radius:999px;'
    'border:1px solid rgba(77,53,51,.35);background:transparent;color:#4d3533;cursor:pointer}'
    '.site-foot{text-align:center;padding:18px;font-size:13px;opacity:.85}'
    '@media (prefers-reduced-motion: reduce){.boot-spin{animation-duration:2.6s}'
    '.boot-bar i{animation-duration:2.6s}.skel-line{animation-duration:3s}}'
    '@media (prefers-color-scheme: dark){'
    'html{color:#ded5cb;background:#100d0a}'
    'a{color:#f3ece6}'
    '.boot-title,.boot .boot-static{color:#ded5cb}'
    '.boot-note{color:rgba(222,213,203,.7)}'
    '.boot-spin{border-color:rgba(222,213,203,.2);border-top-color:#ded5cb}'
    '.boot-bar{background:rgba(222,213,203,.16)}'
    '.boot-bar i{background:#6fbfa5}'
    '.skel-note{color:rgba(222,213,203,.5)}'
    '.skel-card{background:#171310;border-color:rgba(222,213,203,.16)}'
    '.skel-line{background:linear-gradient(90deg,rgba(222,213,203,.08),rgba(222,213,203,.18),rgba(222,213,203,.08))}'
    '.skel-opt i{background:rgba(222,213,203,.16)}'
    '.boot-reload{border-color:rgba(222,213,203,.4);color:#ded5cb}'
    '}'
)

P = 'index.html'
s = open(P, encoding='utf-8').read()
m = re.search(r'<style>([^<]*?)</style>', s, re.S)
if not m:
    raise SystemExit('index.html: the inline critical block was not found')
if m.group(1) == CRITICAL:
    print('already exactly this')
    sys.exit(0)
s = s[:m.start(1)] + CRITICAL + s[m.end(1):]
open(P, 'w', encoding='utf-8').write(s)
print(f'critical block written ({len(CRITICAL)} bytes)')
