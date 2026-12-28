#!/usr/bin/env python3
"""Fail when the question data changed but the build number did not.

/data/ is served stale-while-revalidate now, so a data-only push does reach a
returning student on the next open. This check is the other half: it stops a
push that changes the data from going out under an old build number at all, so
the bundle and the data can never be one build apart.

    python3 scripts/check_data_version.py --stamp     # record the current state
    python3 scripts/check_data_version.py --check      # exit 1 if data moved
"""
import hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, 'data', '.manifest.json')


def version(ref=None):
    import subprocess
    if ref:
        sw = subprocess.run(['git', 'show', '%s:sw.js' % ref], cwd=ROOT, capture_output=True).stdout.decode('utf-8', 'ignore')
    else:
        sw = open(os.path.join(ROOT, 'sw.js'), encoding='utf-8').read()
    m = re.search(r"erd313-v(\d+)", sw)
    return int(m.group(1)) if m else 0


def fingerprint(ref=None):
    """Hash the data files, from the working tree or from a git ref.

    Stamping from the published ref (origin/main) is what makes the check mean
    something: it records what is actually deployed, so local edits show up as a
    difference instead of being blessed by a stamp taken after they were made.
    """
    import subprocess
    out = {}
    names = [n for n in sorted(os.listdir(os.path.join(ROOT, 'data')))
             if n.endswith('.csv')]
    for name in names:
        if ref:
            blob = subprocess.run(['git', 'show', '%s:data/%s' % (ref, name)], cwd=ROOT,
                                  capture_output=True).stdout
            if not blob:
                continue
            out[name] = hashlib.sha256(blob).hexdigest()[:16]
        else:
            out[name] = hashlib.sha256(open(os.path.join(ROOT, 'data', name), 'rb').read()).hexdigest()[:16]
    return out


def main(argv):
    v = version()
    if '--stamp' in argv:
        ref = argv[argv.index('--stamp') + 1] if len(argv) > argv.index('--stamp') + 1 else 'origin/main'
        fp = fingerprint(ref)
        v = version(ref)
        json.dump({'version': v, 'files': fp, 'from': ref}, open(MANIFEST, 'w', encoding='utf-8'), indent=0, sort_keys=True)
        print('stamped %d data files at v%d from %s' % (len(fp), v, ref))
        return 0
    fp = fingerprint()
    if not os.path.exists(MANIFEST):
        print('no manifest yet: run --stamp once')
        return 1
    old = json.load(open(MANIFEST, encoding='utf-8'))
    changed = sorted(k for k in set(old['files']) | set(fp) if old['files'].get(k) != fp.get(k))
    if not changed:
        print('data matches v%d' % v)
        return 0
    if v != old['version']:
        print('data changed and the build number moved v%d -> v%d: fine' % (old['version'], v))
        return 0
    print('REFUSING: %d data file(s) changed but the build number is still v%d' % (len(changed), v))
    for c in changed[:20]:
        print('  ', c)
    print('bump it: python3 scripts/build_site.py --version %d' % (v + 1))
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
