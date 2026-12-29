#!/usr/bin/env python3
"""Night-shift rotation checks: one function per area, each printing a verdict.

    python3 scripts/night_pass.py            # all areas
    python3 scripts/night_pass.py 3 7        # named areas only
"""
import json, glob, os, re, sys
DATA='data'; SKIP={'index','slim','slimtext','slides'}
files={}
for f in sorted(glob.glob(os.path.join(DATA,'*.csv'))):
    stem=os.path.basename(f)[:-4]
    if stem not in SKIP: files[stem]=json.load(open(f,encoding='utf-8'))
QS=[(s,q) for s,o in files.items() for q in o['questions']]
ids={q['n'] for s,q in QS}
MOJI=re.compile(r'â€|Ã[\x80-\xbf]|ï¿½|\ufffd|Ã¢|â€™|â€œ')
def report(n, name, findings, extra=''):
    print('PASS %-2d %-42s %s' % (n, name, 'clean' if not findings else '%d finding(s)' % len(findings)))
    for x in findings[:8]: print('        ', x)
    if extra: print('        ', extra)

def p1():
    f=[]
    for s,q in QS:
        if not str(q.get('prompt') or '').strip(): f.append('%s:%s empty prompt'%(s,q['n']))
        if len(str(q.get('prompt') or ''))<8: f.append('%s:%s prompt too short to be a question'%(s,q['n']))
        o=q.get('o') or []
        if any(not str(x).strip() for x in o): f.append('%s:%s empty option'%(s,q['n']))
        if len(o)!=len({x.strip().lower() for x in o}): f.append('%s:%s duplicate option text'%(s,q['n']))
    report(1,'bank structure',f)
def p2():
    f=[]
    for s,q in QS:
        blob=json.dumps(q,ensure_ascii=False)
        if MOJI.search(blob): f.append('%s:%s mojibake'%(s,q['n']))
        if re.search(r'\bundefined\b|\bNaN\b', blob): f.append('%s:%s undefined/NaN in text'%(s,q['n']))
        if q['p']!=s: f.append('%s:%s p=%s'%(s,q['n'],q['p']))
    report(2,'import damage / encoding',f)
def p3():
    f=[]
    for s,q in QS:
        o=q.get('o') or []; c=q.get('c')
        if o and not q.get('incomplete') and not (isinstance(c,int) and 0<=c<len(o)): f.append('%s:%s key out of range'%(s,q['n']))
        if not o and not q.get('incomplete') and c!=-1 and not (q.get('t')=='tf' and c in (0,1)): f.append('%s:%s written with key'%(s,q['n']))
    report(3,'answer-key shape',f)
def p4():
    f=[]
    for s,q in QS:
        for ref in (q.get('dupOf') or []):
            ref=str(ref)
            if ':' in ref:
                rs,rn=ref.split(':',1)
                if rn not in {x['n'] for x in files.get(rs,{}).get('questions',[])}:
                    f.append('%s:%s dupOf %s missing'%(s,q['n'],ref))
            elif ref not in ids:
                f.append('%s:%s dupOf %s missing'%(s,q['n'],ref))
    n=sum(len(q.get('dupOf') or []) for s,q in QS)
    report(4,'duplicate links resolve',f,'%d links'%n)
def p5():
    f=[]
    for s,q in QS:
        img=q.get('img') or ''
        if img and img.startswith('./data/qimg/'):
            if not os.path.exists(img[2:]): f.append('%s:%s missing %s'%(s,q['n'],img))
    report(5,'figure files exist',f)
def p6():
    f=[]
    src=open('sw.js',encoding='utf-8').read()
    core=re.search(r'const CORE ?= ?\[(.*?)\];',src,re.S).group(1)
    paths=re.findall(r'"\./([^"?]+)',core)
    for p in paths:
        if p and not os.path.exists(p): f.append('CORE missing %s'%p)
    report(6,'service worker precache list',f,'%d paths'%len(paths))
def p7():
    f=[]
    tv={'mention','blank','compare','term','vignette','order','odd','tf','match','mcq'}
    for s,q in QS:
        if 't' in q and q['t'] not in tv: f.append('%s:%s t=%r'%(s,q['n'],q['t']))
    report(7,'written-path field values',f)
def p8():
    f=[]
    for s,o in files.items():
        seen={}
        for q in o['questions']:
            if q['n'] in seen: f.append('%s:%s numbered twice'%(s,q['n']))
            seen[q['n']]=1
    report(8,'question numbers unique per lecture',f)
AREAS={1:p1,2:p2,3:p3,4:p4,5:p5,6:p6,7:p7,8:p8}

# --- passes 9, 10, 14, 16, 19 (added during the night) -----------------------
def _norm(t):
    t = str(t or '').lower()
    t = re.sub(r'^\s*\d+[.):\-]?\s*', '', t)
    return re.sub(r'[^a-z0-9\u0600-\u06ff]+', ' ', t).strip()

def p9():
    groups = {}
    for s, q in QS:
        groups.setdefault(_norm(q.get('prompt')), []).append((s, q))
    dup = {k: v for k, v in groups.items() if k and len(v) > 1}
    unlabelled = [(v[0][0] + ':' + v[0][1]['n'], len(v)) for k, v in dup.items()
                  if not any(x[1].get('dupOf') or x[1].get('appearedIn') for x in v)]
    report(9, 'duplicates and their labels', unlabelled[:41],
           '%d clusters over %d items; %d clusters carry no repeat label' % (
               len(dup), sum(len(v) for v in dup.values()), len(unlabelled)))

def p10():
    f = []
    for s, q in QS:
        if not q.get('own'):
            continue
        blob = ' '.join((q.get('details') or []) + [q.get('correction') or ''])
        if not re.search(r'solved|AI|site|site\'s own|from the handout|handout', blob, re.I):
            f.append('%s:%s own answer with no note saying the site wrote it' % (s, q['n']))
    report(10, 'provenance labels', f, '%d own answers' % sum(1 for s, q in QS if q.get('own')))

def p14():
    idx = json.load(open(os.path.join(DATA, 'index.csv'), encoding='utf-8'))
    f = []
    for stem, o in files.items():
        # the index counts the questions a student can actually meet: incomplete items are out
        # the index counts what a student can meet: no incomplete items, and no lecture-notice cards
        gradable = [q for q in o['questions'] if not q.get('incomplete') and not q.get('meta')]
        if idx['lectures'].get(stem, {}).get('n') != len(gradable):
            f.append('%s: index says %r, file has %d gradable' % (stem, idx['lectures'].get(stem, {}).get('n'), len(gradable)))
    tot = idx['counts']['entries']
    counted = [q for s, q in QS if not q.get('meta')]
    if tot != len(counted):
        f.append('index total %d, files hold %d countable' % (tot, len(counted)))
    report(14, 'displayed numbers vs files', f, '%d entries, %d unique' % (tot, idx['counts']['unique']))

def p16():
    f = []
    html = open('index.html', encoding='utf-8').read()
    sw = open('sw.js', encoding='utf-8').read()
    hv = set(re.findall(r'\?v=(\d+)', html))
    sv = re.search(r"erd313-v(\d+)", sw)
    if not sv:
        f.append('no version in the worker cache name')
    elif hv != {sv.group(1)}:
        f.append('index.html asks for v%s, the worker caches v%s' % (sorted(hv), sv.group(1)))
    if 'no-store' not in sw:
        f.append('the data rule is not stale-while-revalidate')
    report(16, 'service worker and versioning', f, 'page v%s, worker v%s' % (sorted(hv), sv.group(1) if sv else '?'))

def p19():
    f = []
    blob = ''.join(open(x, encoding='utf-8').read() for x in glob.glob('*.js'))
    if re.search(r'service_role|serviceRole|SUPABASE_SERVICE', blob):
        f.append('a service-role key appears in the bundle')
    for m in set(re.findall(r'eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}', blob)):
        role = 'anon'
        try:
            import base64
            payload = m.split('.')[1]
            payload += '=' * (-len(payload) % 4)
            role = json.loads(base64.urlsafe_b64decode(payload)).get('role', '?')
        except Exception:
            pass
        if role != 'anon':
            f.append('a JWT with role %r is in the bundle' % role)
    priv = open('PrivacyPage-37H4Z7EJ.js', encoding='utf-8').read()
    if 'If you sign in with Google' in priv:
        f.append('the privacy page still describes a Google sign-in')
    report(19, 'accounts, secrets, privacy page', f, 'one public anon key expected')
AREAS.update({9: p9, 10: p10, 14: p14, 16: p16, 19: p19})
def p11():
    f = []
    ar = [(s, q) for s, q in QS if (q.get('ar') or '').strip()]
    for s, q in ar:
        t = q['ar']
        if re.search(r'\ufffd|\u00e2\u20ac', t): f.append('%s:%s mojibake in Arabic' % (s, q['n']))
        if not re.search(r'[\u0600-\u06ff]', t): f.append('%s:%s Arabic field has no Arabic' % (s, q['n']))
        if '  ' in t: f.append('%s:%s double space in Arabic' % (s, q['n']))
        # western digits are right inside medical notation (46,XY, pH 7.5, 21-hydroxylase);
        # only a pure-Arabic line carrying them is a typography question
        # a percentage and a numbered chemical name are notation, not typography
        bare = re.sub(r'\d+(?:\s*[-\u2013]\s*\d+)?\s*%', '', re.sub(r'\d+-[\u0600-\u06ff]', '', t))
        if re.search(r'[0-9]', bare) and not re.search(r'[A-Za-z]', bare):
            f.append('%s:%s western digits in a pure-Arabic line' % (s, q['n']))
    report(11, 'Arabic line hygiene', f, '%d Arabic lines' % len(ar))

def p13():
    f = []
    sections = 0
    audio_dir = os.path.join(DATA, 'explain', 'audio')
    for path in glob.glob(os.path.join(DATA, 'explain', '*.json')):
        d = json.load(open(path, encoding='utf-8'))
        for sec in d.get('sections') or []:
            sections += 1
            a = sec.get('audio') or {}
            if not isinstance(a, dict) or not a.get('file'):
                f.append('%s: a section with no recording' % os.path.basename(path)); continue
            fp = os.path.join(audio_dir, a['file'])
            if not os.path.exists(fp):
                f.append('%s: declared but missing' % a['file']); continue
            if a.get('bytes') and abs(os.path.getsize(fp) - a['bytes']) > 1:
                f.append('%s: declared %s B, file %d B' % (a['file'], a['bytes'], os.path.getsize(fp)))
    report(13, 'recordings against their sections', f, '%d sections' % sections)
AREAS.update({11: p11, 13: p13})


if __name__ == '__main__':
    want = [int(a) for a in sys.argv[1:] if a.isdigit()] or sorted(AREAS)
    for n in want:
        AREAS[n]()
