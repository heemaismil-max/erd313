#!/usr/bin/env python3
"""Build 691, part six: make build_site.py --check aware of the deferred list.

Two fixes made by hand after the worker patch landed, folded back in here so the
replay chain reproduces the file exactly: the deferred set has to be read before
the loop that decides whether a chunk is accounted for, and that loop has to
accept a deferred chunk as accounted for.

Replay: python3 scripts/patch_691_check.py
"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

P = 'scripts/build_site.py'
s = open(P, encoding='utf-8').read()

loop = '''    for name in chunks_from("main.js"):
        if name != "main.js" and name not in listed:
            problems.append(f"{name} is imported but not precached")'''
fixed = '''    dgrp = re.search(r"const DEFER = \\[([^\\]]*)\\]", sw)
    deferred = set(re.findall(r'"\\./([^"?]+)"', dgrp.group(1))) if dgrp else set()
    for name in chunks_from("main.js"):
        if name != "main.js" and name not in listed and name not in deferred:
            problems.append(f"{name} is imported but neither precached nor deferred")'''
if loop in s:
    s = s.replace(loop, fixed)

stale = '''    deferred = set(re.findall(r'"\\./([^"?]+)"', re.search(r"const DEFER = \\[([^\\]]*)\\]", sw).group(1))) if re.search(r"const DEFER = \\[([^\\]]*)\\]", sw) else set()
'''
if s.count(stale):
    s = s.replace(stale, '')

open(P, 'w', encoding='utf-8').write(s)
print('check() updated')
