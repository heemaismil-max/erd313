#!/usr/bin/env python3
"""Build 691, part four: a card is not a question, so it needs its own key.

The first pass keyed the deck's marks on the card's question number, and a card
carries no number: every mark landed on "undefined". A card is identified by its
lecture, its slide and a hash of its question text, which survives a rebuild as
long as the card's wording does.

Replay: python3 scripts/patch_691_cards.py
"""
import os, sys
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

LEC = 'Lecture-8B0B9A6A.js'
sub(LEC, 'function SkelCard({',
    'function cardKey(c){let t=c.p+":"+c.slide+":",n=0,s=String(c.front||"");'
    'for(let r=0;r<s.length;r+=1)n=(n*31+s.charCodeAt(r))%1e9;return t+n}\n'
    'function SkelCard({', 'card key')
sub(LEC, 'cardMarkOf=ee?cardMarks[String(ee.n)]||"":"",knownCount=F.filter(t=>cardMarks[String(t.n)]==="known").length',
    'cardMarkOf=ee?cardMarks[cardKey(ee)]||"":"",knownCount=F.filter(t=>cardMarks[cardKey(t)]==="known").length',
    'badge and count by card key')
sub(LEC, 'markCard=t=>{ee&&(o.setCard(ee.n,t),', 'markCard=t=>{ee&&(o.setCard(cardKey(ee),t),', 'mark by card key')
sub(LEC, 'let t=F.findIndex(c=>!cardMarks[String(c.n)]);', 'let t=F.findIndex(c=>!cardMarks[cardKey(c)]);', 'resume by card key')

sub('chunk-B7276189.js',
    'function cardMarks(e){let t={};return!e||typeof e!="object"||(Object.entries(e).forEach(([n,s])=>{'
    'let r=Number(n);T(r)&&(s==="known"||s==="again")&&(t[n]=s)}),t)}',
    'function cardMarks(e){let t={};if(!e||typeof e!="object")return t;let n=0;'
    'return Object.entries(e).forEach(([s,r])=>{if(n>=6000)return;'
    '/^[A-Za-z0-9]{1,8}:\\d{1,3}:\\d{1,9}$/.test(s)&&(r==="known"||r==="again")&&(t[s]=r,n+=1)}),t}',
    'card key normaliser')
print('patched', len(log), log)
