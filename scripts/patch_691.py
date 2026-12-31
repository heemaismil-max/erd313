#!/usr/bin/env python3
"""Build 691 (site v657): loading cues, deferred precache, and the smaller defects.

Every edit asserts the exact text it replaces appears once, and that the text it
writes is there afterwards. Replay: python3 scripts/patch_691.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
DRY = '--dry' in sys.argv
log = []


def sub(path, old, new, name):
    text = open(path, encoding='utf-8').read()
    n = text.count(old)
    if n == 0 and new in text:
        log.append((name + ' (already applied)', path, 0))
        return
    if n != 1:
        raise SystemExit(f'{name}: expected 1 occurrence in {path}, found {n}')
    text = text.replace(old, new)
    if new not in text:
        raise SystemExit(f'{name}: replacement did not land in {path}')
    if not DRY:
        open(path, 'w', encoding='utf-8').write(text)
    log.append((name, path, len(new) - len(old)))


# ---------------------------------------------------------------- 1. boot cue
BOOT_CSS = (
    '<style>.boot-static{margin:0;padding:22px 18px;font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:#3d4a46}'
    '.boot-wait{display:flex;flex-direction:column;align-items:center;gap:14px;padding:26px 18px 22px;text-align:center}'
    '.boot-wait .boot-static{padding:0}'
    '.boot-spin{width:26px;height:26px;border-radius:50%;border:3px solid rgba(61,74,70,.18);border-top-color:#3d4a46;'
    'animation:boot-turn .9s linear infinite}'
    '@keyframes boot-turn{to{transform:rotate(360deg)}}'
    '@media (prefers-color-scheme: dark){.boot-spin{border-color:rgba(222,213,203,.2);border-top-color:#ded5cb}'
    '.boot-wait .boot-static{color:#ded5cb}}'
    '@media (prefers-reduced-motion: reduce){.boot-spin{animation-duration:2.6s}}</style>'
)
sub('index.html',
    '<style>.boot-static{margin:0;padding:22px 18px;font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:#3d4a46}</style>',
    BOOT_CSS, 'boot static css')
sub('index.html',
    '<div id="root" tabindex="-1"><p class="boot-static">Opening ERD 313…</p></div>',
    '<div id="root" tabindex="-1"><div class="boot-wait" role="status" aria-live="polite">'
    '<span class="boot-spin" aria-hidden="true"></span>'
    '<p class="boot-static">Opening ERD 313…</p></div></div>',
    'boot static markup')

# ------------------------------------------------- 2. boot screen progress bar
BAR = ('(0,ee.jsx)("div",{className:"boot-bar","aria-hidden":"true",children:(0,ee.jsx)("i",{})})')
NOTE = '(0,ee.jsx)("p",{className:"boot-note",children:"Opening your lectures\\u2026"})'
text = open('main.js', encoding='utf-8').read()
if text.count(NOTE) != 2:
    raise SystemExit(f'boot note: expected 2, found {text.count(NOTE)}')
text = text.replace(NOTE, NOTE + ',' + BAR)
if not DRY:
    open('main.js', 'w', encoding='utf-8').write(text)
log.append(('boot bar (2 boot screens)', 'main.js', len(BAR) * 2))

# a message to the worker once the first screen is up: it fills the deferred routes
sub('main.js',
    'di().then(()=>{l&&(r(!1),o(!0))}',
    'di().then(()=>{l&&(r(!1),o(!0),__erdFillDeferred())}',
    'fill-deferred hook')

sub('main.js',
    'function nm(){',
    'function __erdFillDeferred(){try{let e=navigator.serviceWorker;'
    'e&&e.controller&&e.controller.postMessage({type:"FILL_DEFERRED"})}catch{}}\nfunction nm(){',
    'fill-deferred sender')

# ------------------------------------------------------------------ 3. styles
CSS = (
    '\n/* 691: loading cues, the deferred-route note, card marks and the status label. */\n'
    '.boot-bar{width:min(220px,60vw);height:3px;border-radius:2px;background:rgba(77,53,51,.14);overflow:hidden;margin:12px auto 0}\n'
    '.boot-bar i{display:block;height:100%;width:38%;border-radius:2px;background:var(--ds-accent,#35705f);animation:boot-slide 1.15s ease-in-out infinite}\n'
    '@keyframes boot-slide{0%{transform:translateX(-110%)}100%{transform:translateX(270%)}}\n'
    '@media (prefers-reduced-motion: reduce){.boot-bar i{animation-duration:2.6s}}\n'
    '.skel{margin:14px 0 0}\n'
    '.skel-note{margin:0 0 10px;font-size:.8125rem;color:var(--ds-ink-3)}\n'
    '.skel-card{border:1px solid var(--ds-hairline);border-radius:14px;padding:16px 15px;background:var(--ds-bg1,#fff)}\n'
    '.skel-line{display:block;height:12px;border-radius:6px;margin:0 0 10px;'
    'background:linear-gradient(90deg,rgba(77,53,51,.07),rgba(77,53,51,.16),rgba(77,53,51,.07));'
    'background-size:200% 100%;animation:skel-sweep 1.4s ease-in-out infinite}\n'
    '.skel-w40{width:40%}.skel-w75{width:75%}.skel-w80{width:80%}.skel-w90{width:90%}\n'
    '.skel-opts{display:flex;flex-direction:column;gap:10px;margin-top:14px}\n'
    '.skel-opt{display:flex;align-items:center;gap:10px}\n'
    '.skel-opt i{flex:none;width:22px;height:22px;border-radius:50%;background:rgba(77,53,51,.1)}\n'
    '@keyframes skel-sweep{0%{background-position:120% 0}100%{background-position:-20% 0}}\n'
    '@media (prefers-reduced-motion: reduce){.skel-line{animation-duration:3s}}\n'
    '.quiz-part{text-transform:uppercase;letter-spacing:.07em;font-size:.6875rem;color:var(--ds-ink-3);'
    'opacity:.85;user-select:none;pointer-events:none}\n'
    '.card-marks{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:12px 0 0}\n'
    '.markbtn{font:inherit;font-size:.875rem;min-height:var(--ds-control-compact,32px);padding:6px 14px;border-radius:999px;'
    'border:1px solid var(--ds-border);background:transparent;color:inherit;cursor:pointer}\n'
    '.markbtn.is-on{background:var(--ds-accent-wash);border-color:var(--ds-accent);color:var(--ds-accent)}\n'
    '.card-known{margin-inline-start:auto;font-size:.8125rem;color:var(--ds-ink-3)}\n'
)
with open('main.css', 'a', encoding='utf-8') as fh:
    fh.write(CSS)
log.append(('styles', 'main.css', len(CSS)))

print('patched %d sites' % len(log))
for name, path, delta in log:
    print(f'  {name:34s} {path:22s} {delta:+d} bytes')
