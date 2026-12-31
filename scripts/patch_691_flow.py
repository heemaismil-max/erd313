#!/usr/bin/env python3
"""Build 691, part three: the study flow itself.

  * a skeleton card while a lecture's questions are still arriving (there was nothing)
  * focus follows the question, instead of falling back to the top of the page
  * "Explain more" cites a slide only when the answer's own word is on it
  * an empty set says so instead of offering "Run it again" on nothing
  * the card deck keeps a mark per card and reopens where he stopped

Replay: python3 scripts/patch_691_flow.py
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


LEC = 'Lecture-8B0B9A6A.js'

# ---------------------------------------------- 2. skeleton while the bank loads
SKEL = (
    'function SkelCard({loading:t,drill:c}){return t?(0,e.jsxs)("div",{className:"skel","aria-busy":"true",'
    '"aria-live":"polite",children:[(0,e.jsx)("p",{className:"skel-note",children:"Loading this lecture\'s '
    'questions\\u2026"}),(0,e.jsxs)("div",{className:"skel-card",children:['
    '(0,e.jsx)("span",{className:"skel-line skel-w40"}),(0,e.jsx)("span",{className:"skel-line skel-w90"}),'
    '(0,e.jsx)("span",{className:"skel-line skel-w75"}),(0,e.jsx)("div",{className:"skel-opts",children:'
    '[0,1,2,3].map(n=>(0,e.jsxs)("span",{className:"skel-opt",children:[(0,e.jsx)("i",{}),'
    '(0,e.jsx)("span",{className:"skel-line skel-w80"})]},n))})]})]}):(0,e.jsx)("p",{className:"note",'
    'children:c?"No wrong answers left in this lecture.":"The questions for this lecture are still being written."})}'
)
sub(LEC, 'function dh({', SKEL + 'function dh({', 'skeleton component')

sub(LEC,
    'b==="questions"&&(Q.length===0?(0,e.jsx)("p",{className:"note",children:x?"No wrong answers left in this '
    'lecture.":"The questions for this lecture are still being written."}):s&&(0,e.jsxs)("div",{className:"quiz",children:[',
    'b==="questions"&&(Q.length===0?(0,e.jsx)(SkelCard,{loading:!o.ready,drill:x}):s&&(0,e.jsxs)("div",'
    '{className:"quiz",ref:focusQuizRef,children:[',
    'skeleton in the questions tab')

# --------------------------------------------------- 5. focus follows the question
sub(LEC,
    'let _e=(0,u.useRef)(!0);(0,u.useEffect)(()=>{Qe(null),',
    'let _e=(0,u.useRef)(!0),focusQuizRef=(0,u.useRef)(null),focusFirst=(0,u.useRef)(!0),focusSig=(0,u.useRef)("");'
    '(0,u.useEffect)(()=>{let t=focusQuizRef.current;if(!t)return;if(focusFirst.current){focusFirst.current=!1;return}'
    'let c=s?String(s.n)+(v.answers[String(s.n)]?"#":"-"):"";'
    'if(focusFirst.current){focusFirst.current=!1;focusSig.current=c;return}'
    'if(c===focusSig.current)return;focusSig.current=c;'
    'let q=t.querySelector(".verdict")||t.querySelector(".stem");'
    'q&&(q.setAttribute("tabindex","-1"),q.focus({preventScroll:!0}))}),'
    '(0,u.useEffect)(()=>{if(!F.length||!cardFreshRef.current)return;cardFreshRef.current=!1;'
    'let t=F.findIndex(c=>!cardMarks[String(c.n)]);de(t>=0?t:0)},[F,cardMarks]),'
    '(0,u.useEffect)(()=>{Qe(null),',
    'focus + deck resume effects')

sub(LEC,
    'O(l!=null?l:0),_e.current=!0},[n,d,l,f,x])',
    'O(l!=null?l:0),_e.current=!0,focusFirst.current=!0,cardFreshRef.current=!0},[n,d,l,f,x])',
    'reset focus/deck on lecture change')

# ------------------------------------------------------------- 8. per-card marks
sub(LEC,
    '},[ee]);(0,u.useEffect)(()=>{let t=(Ne[n]||[])[h+1];',
    '},[ee]);let cardMarks=o.state.cards||{},cardMarkOf=ee?cardMarks[String(ee.n)]||"":"",'
    'knownCount=F.filter(t=>cardMarks[String(t.n)]==="known").length,cardFreshRef=(0,u.useRef)(!0),'
    'markCard=t=>{ee&&(o.setCard(ee.n,t),p(!1),de(Math.min(F.length-1,j+1)))};'
    '(0,u.useEffect)(()=>{let t=(Ne[n]||[])[h+1];',
    'card mark helpers')

sub(LEC,
    '(0,e.jsx)("span",{className:"card-n",children:r?"Answer":"Question"})',
    '(0,e.jsx)("span",{className:"card-n",children:[r?"Answer":"Question",cardMarkOf?" \\xB7 "+cardMarkOf:""]})',
    'card mark badge')

sub(LEC,
    'de(Math.min(F.length-1,j+1))},disabled:j>=F.length-1,children:"Next \\u203A"})]}),(0,e.jsx)(Do,{',
    'de(Math.min(F.length-1,j+1))},disabled:j>=F.length-1,children:"Next \\u203A"})]}),'
    '(0,e.jsxs)("div",{className:"card-marks",children:['
    '(0,e.jsx)("button",{type:"button",className:`markbtn${cardMarkOf==="known"?" is-on":""}`,'
    '"aria-pressed":cardMarkOf==="known",onClick:()=>markCard("known"),children:"I knew it"}),'
    '(0,e.jsx)("button",{type:"button",className:`markbtn${cardMarkOf==="again"?" is-on":""}`,'
    '"aria-pressed":cardMarkOf==="again",onClick:()=>markCard("again"),children:"Show again"}),'
    '(0,e.jsxs)("span",{className:"card-known",children:[knownCount," of ",F.length," known"]})]}),'
    '(0,e.jsx)(Do,{',
    'card mark buttons')

# --------------------------------------------------------------- 6. slide citation
sub('chunk-C97B6622.js',
    'main.forEach((t) => w.set(t, 1));\n  others.forEach((t) => { if (!w.has(t)) w.set(t, 0.35); });',
    'main.forEach((t) => w.set(t, 1));\n'
    '  // The answer\'s own words, where the options do not share them: the one signal that a slide\n'
    '  // is about this question rather than about the same organ.\n'
    '  k(e).forEach((t) => w.set(t, 2.5));\n'
    '  others.forEach((t) => { if (!w.has(t)) w.set(t, 0.35); });',
    'answer words weigh more')

OLD_O = '''function O(e) {
  let ranked = d(e);
  if (!ranked.length || ranked[0].hit < 3) return [];
  let top = ranked[0].hit,
    strong = top >= 12 && ranked[0].terms >= 3,
    cut = strong ? Math.max(6, top * 0.5) : 0;
  return ranked
    .filter((r) => r.hit >= cut)
    .slice(0, 2)
    .map((r) => ({ slide: r.slide, text: r.text, hit: Math.round(r.hit), why: r.why, loose: !strong || r.hit < 10 }));
}'''
NEW_O = '''function O(e) {
  // A citation is a claim that this slide says this. Half the old matches were a slide about the
  // same organ, so the bar is now the answer's own word: it has to be on the slide, and on no more
  // than two slides of the deck, or the block shows nothing at all.
  let ranked = d(e);
  if (!ranked.length) return [];
  let anchors = k(e);
  if (!anchors.size) return [];
  let df = new Map();
  ranked.forEach((r) => {
    new Set(l(__slideBody(r.text))).forEach((w) => {
      if (anchors.has(w)) df.set(w, (df.get(w) || 0) + 1);
    });
  });
  let rare = new Set(Array.from(anchors).filter((w) => (df.get(w) || 0) >= 1 && (df.get(w) || 0) <= 2));
  if (!rare.size) return [];
  let pool = ranked.filter((r) => {
    let toks = new Set(l(__slideBody(r.text)));
    return Array.from(rare).some((w) => toks.has(w));
  });
  if (!pool.length) return [];
  let top = pool[0];
  if (top.hit < 8 || top.terms < 2) return [];
  return pool
    .filter((r) => r.hit >= Math.max(8, top.hit * 0.6))
    .slice(0, 2)
    .map((r) => ({ slide: r.slide, text: r.text, hit: Math.round(r.hit), why: r.why, loose: !1 }));
}'''
sub('chunk-C97B6622.js', OLD_O, NEW_O, 'strict citation')

# ------------------------------------------------------------ 7. an empty set
sub('Paper-CEF45BA4.js',
    'function ae({store:O,go:F,title:w,subtitle:$,queue:m})',
    'function ae({store:O,go:F,title:w,subtitle:$,queue:m,empty:Oe})',
    'paper takes an empty note')

sub('Paper-CEF45BA4.js',
    'if(D||!n){let t=v.length?Math.round(R/v.length*100):0;return',
    'if(!o.length)return(0,e.jsxs)("div",{className:"paper",children:[(0,e.jsx)(q,{fallback:"/"}),'
    '(0,e.jsxs)(S,{label:w,children:[(0,e.jsx)("p",{className:"home-line",children:$}),'
    '(0,e.jsx)("p",{className:"note",children:Oe||"There are no questions in this set on the site yet."}),'
    '(0,e.jsx)("div",{className:"row-btns",children:(0,e.jsx)(c,{variant:"secondary",onClick:()=>F("/"),'
    'children:"Back to the block"})})]})]});'
    'if(D||!n){let t=v.length?Math.round(R/v.length*100):0;return',
    'empty set page')

sub('main.js',
    'subtitle:`${De(D.length,"question")} on ${q?q.title:s[2]} \\xB7 marked as you go`,queue:D.map(F=>F.n)}):wn',
    'subtitle:`${De(D.length,"question")} on ${q?q.title:s[2]} \\xB7 marked as you go`,queue:D.map(F=>F.n),'
    'empty:s[1]==="gd"?"This lecture has no group-discussion questions on the site yet.":'
    '"This lecture has no quiz or formative questions on the site yet."}):wn',
    'empty note from the set route')

# ----------------------------------------------------------------- 8. the store
sub('chunk-B7276189.js',
    'written:l,timer:ve(t.timer)}}',
    'written:l,cards:cardMarks(t.cards),timer:ve(t.timer)}}',
    'cards survive a reload')

sub('chunk-B7276189.js',
    'function Ee(e){let t={};return!e||typeof e!="object"||',
    'function cardMarks(e){let t={};return!e||typeof e!="object"||'
    '(Object.entries(e).forEach(([n,s])=>{let r=Number(n);T(r)&&(s==="known"||s==="again")&&(t[n]=s)}),t)}\n'
    'function Ee(e){let t={};return!e||typeof e!="object"||',
    'card mark normaliser')

sub('chunk-B7276189.js',
    'function qe(c,u){g(f=>{let p={...f.written},y=u.slice(0,ie);',
    'function cardSet(c,u){g(f=>({...f,cards:{...(f.cards||{}),[String(c)]:u}}))}\n'
    'function qe(c,u){g(f=>{let p={...f.written},y=u.slice(0,ie);',
    'card mark setter')

sub('chunk-B7276189.js',
    'setWritten:qe,setInk:ze,',
    'setWritten:qe,setCard:cardSet,setInk:ze,',
    'card mark setter exported')

sub('chunk-DF06658E.js',
    'function ne(){return{track:{},answers:{},reviews:{},exam:null,last:null,theme:"auto",flags:{},notes:{},misses:{},',
    'function ne(){return{track:{},answers:{},reviews:{},exam:null,last:null,theme:"auto",flags:{},notes:{},cards:{},misses:{},',
    'default state has cards')

print('patched %d sites' % len(log))
for name, path, delta in log:
    print(f'  {name:34s} {path:22s} {delta:+d} bytes')
