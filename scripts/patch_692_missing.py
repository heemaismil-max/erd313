#!/usr/bin/env python3
"""Build 692: a held-out deep link says so on the page, not in a toast that leaves.

A citation link to a question that is held out of practice lands on question 1,
because the held question is not in the lecture's practice set. That fallback is
right; what was wrong is that the only explanation was a fixed-position toast that
removed itself after nine seconds, so a student arriving from a citation saw a
different question and nothing that stayed on the page to say why.

The notice is now part of the question panel: it names the question that was
asked for, says it is held out, stays until it is dismissed or another question is
picked, and has a Dismiss button. The message text still comes from
__missingQuestion; only the delivery changed.

Also: sw.js carried `const BUILD = CACHE.replace("erd313-v656", "")`, dead since
build 656 - removed.

Replay: python3 scripts/patch_692_missing.py
"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
log = []


def sub(path, old, new, name):
    text = open(path, encoding='utf-8').read()
    n = text.count(old)
    if n == 0 and new in text:
        log.append(name + ' (already applied)')
        return
    if n != 1:
        raise SystemExit(f'{name}: expected 1, found {n} in {path}')
    open(path, 'w', encoding='utf-8').write(text.replace(old, new))
    log.append(name)


LEC = 'Lecture-58D8EA91.js'

# 1. the message builder returns its words instead of building a toast
OLD_FN = '''function __missingQuestion(id) {
  try {
    var old = document.getElementById('erd-missing-q');
    if (old && old.parentNode) old.parentNode.removeChild(old);
    var el = document.createElement('div');
    el.id = 'erd-missing-q';
    el.setAttribute('role', 'status');
    el.style.cssText = 'position:fixed;left:12px;right:12px;bottom:16px;z-index:2147482000;' +
      'padding:12px 14px;border-radius:12px;background:#2a2118;color:#f5efe8;' +
      'font:500 13px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;box-shadow:0 6px 24px rgba(0,0,0,.3)';
    el.textContent = 'Question ' + id + ' is held out of practice, so it is not in this lecture\\'s set. Pick another one from the Questions tab.';
    document.body.appendChild(el);
    setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 9000);
  } catch (e) {}
}'''
NEW_FN = '''function __missingQuestion(id) {
  return 'Question ' + id + ' is held out of practice, so it is not in this lecture\\'s set. ' +
    'The first question is shown instead: pick another one below, or dismiss this to carry on from here.';
}'''
sub(LEC, OLD_FN, NEW_FN, 'missing-question message builder')

# 2. state for it
sub(LEC, '[b,y]=(0,u.useState)(R),', '[b,y]=(0,u.useState)(R),[missingQ,setMissingQ]=(0,u.useState)(null),',
    'notice state')

# 3. the fallback sets it instead of raising a toast
sub(LEC, 'c<0&&__missingQuestion(d);oe(c>=0?c:0);',
    'c<0&&setMissingQ({id:String(d),text:__missingQuestion(d)});oe(c>=0?c:0);',
    'fallback sets the notice')

# 4. the notice sits at the top of the question panel
NOTICE = ('missingQ&&(0,e.jsxs)("div",{className:"q-missing",role:"status","aria-live":"polite",children:['
          '(0,e.jsx)("p",{className:"q-missing-text",children:missingQ.text}),'
          '(0,e.jsx)("button",{type:"button",className:"q-missing-x",onClick:()=>setMissingQ(null),'
          'children:"Dismiss"})]}),')
sub(LEC, '(0,e.jsxs)("div",{className:"quiz",ref:focusQuizRef,children:[',
    '(0,e.jsxs)("div",{className:"quiz",ref:focusQuizRef,children:[' + NOTICE,
    'notice rendered in the panel')

# 5. picking another question clears it
sub(LEC, 'onClick:()=>{oe(Math.max(0,G-1)),window.scrollTo(0,0)}',
    'onClick:()=>{oe(Math.max(0,G-1)),setMissingQ(null),window.scrollTo(0,0)}',
    'clear on Back')
sub(LEC, 'onClick:()=>{oe(Math.min(Q.length-1,G+1)),window.scrollTo(0,0)}',
    'onClick:()=>{oe(Math.min(Q.length-1,G+1)),setMissingQ(null),window.scrollTo(0,0)}',
    'clear on Next')

# 6. styles
CSS = (
    '\n/* 692: the held-out deep link says so on the page. */\n'
    '.q-missing{display:flex;gap:12px;align-items:flex-start;margin:0 0 14px;padding:12px 14px;'
    'border-radius:12px;border:1px solid var(--ds-border);background:var(--ds-accent-wash,rgba(53,112,95,.1))}\n'
    '.q-missing-text{margin:0;flex:1 1 auto;font-size:.875rem;line-height:1.5}\n'
    '.q-missing-x{flex:none;font:inherit;font-size:.8125rem;min-height:var(--ds-control-compact,32px);'
    'padding:6px 12px;border-radius:999px;border:1px solid var(--ds-border);background:transparent;'
    'color:inherit;cursor:pointer}\n'
)
with open('main.css', 'a', encoding='utf-8') as fh:
    fh.write(CSS)
log.append('notice styles')

# 7. the dead BUILD constant
sub('sw.js', 'const BUILD = CACHE.replace("erd313-v656","");\n', '', 'dead BUILD removed')
sub('sw.js', 'const BUILD = CACHE.replace("erd313-v667","");\n', '', 'dead BUILD removed')

print('patched', len(log), log)
