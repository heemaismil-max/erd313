#!/usr/bin/env python3
"""Stamp a build number on the built site and rebuild the service worker's precache list.

The site is shipped as built files, so the build step is this: one version number
in index.html and in the worker's cache name, and a precache list that is read
out of the import graph instead of being kept by hand. A chunk that the app
loads lazily is in the list because main.js imports it, not because someone
remembered to add it.

    python3 scripts/build_site.py --version 332
    python3 scripts/build_site.py --check     # is every import precached?
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.html")
SW = os.path.join(ROOT, "sw.js")
NOT_FOUND = os.path.join(ROOT, "404.html")
# GitHub Pages serves a project site under /<repo>/. 404.html has to name that
# path absolutely (a relative one breaks on a deep link), so the path lives here
# and is stamped into the file: renaming the repo is one flag and a rebuild.
BASE = "/erd313"

# Files the app reads at runtime that no import statement names.
# slimtext.csv is the search index: 388 KB, more than half of a cold open, and nothing a
# student needs before they search. The worker fetches it on the first search and keeps it
# (stale-while-revalidate, network on a miss), so leaving it out of the precache costs one
# request later and saves the whole file on the first visit.
DATA = ["./data/index.csv", "./data/coverage.json", "./phone-more.js"]
IMPORT_RE = re.compile(r'(?:from|import)\s*\(?\s*"\./([A-Za-z0-9._-]+\.js)"')
# A static import is on the first screen's path; import(...) is a route, opened later.
STATIC_RE = re.compile(r'(?:^|[;}])\s*import\s*(?:[A-Za-z0-9_${},*\s]+from\s*)?"\./([A-Za-z0-9._-]+\.js)"')


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def chunks_from(entry):
    """Every JS file reachable from entry by relative import, in a stable order."""
    seen, queue = [], [entry]
    while queue:
        name = queue.pop(0)
        if name in seen:
            continue
        path = os.path.join(ROOT, name)
        if not os.path.exists(path):
            raise SystemExit(f"import names a file that is not there: {name}")
        seen.append(name)
        for found in IMPORT_RE.findall(read(path)):
            if found not in seen:
                queue.append(found)
    return seen


def static_chunks(entry):
    """The files the entry bundle needs before it can render: static imports only."""
    seen, queue = [], [entry]
    while queue:
        name = queue.pop(0)
        if name in seen:
            continue
        seen.append(name)
        for found in STATIC_RE.findall(read(name)):
            if found not in seen:
                queue.append(found)
    return seen


def build(version):
    index = read(INDEX)
    if version:
        index = re.sub(r"main\.css\?v=[A-Za-z0-9._-]+", f"main.css?v={version}", index)
        index = re.sub(r"boot-css\.js\?v=[A-Za-z0-9._-]+", f"boot-css.js?v={version}", index)
        index = re.sub(r"main\.js\?v=[A-Za-z0-9._-]+", f"main.js?v={version}", index)
        write(INDEX, index)
    current = re.search(r"main\.js\?v=([A-Za-z0-9._-]+)", index)
    version = version or (current.group(1) if current else None)
    if not version:
        raise SystemExit("index.html has no main.js?v= to read the version from")

    chunks = chunks_from("main.js")
    # The shell is deliberately NOT precached. A navigation is answered network-first and the copy
    # kept for the offline fallback is the one that navigation just fetched; seeding it at install
    # time instead is how a worker ends up holding a document from before a deploy, which then
    # describes a build whose files do not match it.
    eager = set(static_chunks("main.js"))
    core = [f"./main.js?v={version}", f"./main.css?v={version}", f"./boot-css.js?v={version}"]
    core += [f"./{name}" for name in sorted(chunks) if name in eager and name != "main.js"]
    core += DATA + ["./manifest.json"]
    defer = [f"./{name}" for name in sorted(chunks) if name not in eager and name != "main.js"]
    for url in core:
        if url.startswith("./") and "?" not in url and url != "./":
            if not os.path.exists(os.path.join(ROOT, url[2:])):
                raise SystemExit(f"precache lists a file that is not there: {url}")

    sw = read(SW)
    sw = re.sub(r"const CACHE = '[^']+';", f"const CACHE = 'erd313-v{version}';", sw)
    core_line = "const CORE = [" + ",".join(f'"{u}"' for u in core) + "];"
    sw, n = re.subn(r"const CORE = \[[^\]]*\];", core_line.replace("\\", "\\\\"), sw, count=1)
    if n != 1:
        raise SystemExit("sw.js has no CORE list to replace")
    defer_line = "const DEFER = [" + ",".join(f'"{u}"' for u in defer) + "];"
    sw, n = re.subn(r"const DEFER = \[[^\]]*\];", defer_line.replace("\\", "\\\\"), sw, count=1)
    if n != 1:
        raise SystemExit("sw.js has no DEFER list to replace")
    write(SW, sw)
    print(f"v{version}: {len(core)} precached URLs, {len(defer)} deferred route chunks, "
          f"{len(chunks)} js files in the import graph")
    return 0


def stamp_base(base):
    """Point 404.html's absolute paths at the repository's own path."""
    text = read(NOT_FOUND)
    found = set(re.findall(r'="(/[A-Za-z0-9._-]+)/', text))
    if not found:
        raise SystemExit("404.html has no absolute base path to stamp")
    for old in found:
        text = text.replace(f'="{old}/', f'="{base}/')
    write(NOT_FOUND, text)
    print(f"404.html stamped with base {base} (was {', '.join(sorted(found))})")
    return 0


def check():
    index = read(INDEX)
    current = re.search(r"main\.js\?v=([A-Za-z0-9._-]+)", index)
    version = current.group(1) if current else "?"
    sw = read(SW)
    cache = re.search(r"const CACHE = '([^']+)'", sw)
    core = re.search(r"const CORE = \[([^\]]*)\]", sw)
    problems = []
    if not cache or cache.group(1) != f"erd313-v{version}":
        problems.append(f"worker cache {cache.group(1) if cache else '?'} does not match page v{version}")
    listed = set(re.findall(r'"\./([^"?]+)"', core.group(1))) if core else set()
    dgrp = re.search(r"const DEFER = \[([^\]]*)\]", sw)
    deferred = set(re.findall(r'"\./([^"?]+)"', dgrp.group(1))) if dgrp else set()
    for name in chunks_from("main.js"):
        if name != "main.js" and name not in listed and name not in deferred:
            problems.append(f"{name} is imported but neither precached nor deferred")
    for url in DATA:
        if url[2:] not in listed:
            problems.append(f"{url} is not precached")
    for name in chunks_from("main.js"):
        if name != "main.js" and name not in listed and name not in deferred:
            problems.append(f"{name} is imported but neither precached nor deferred")
    for name in listed:
        if not os.path.exists(os.path.join(ROOT, name)):
            problems.append(f"{name} is precached but missing")
    if problems:
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"v{version}: every lazy chunk, data file and the worker cache agree")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--check" in args:
        sys.exit(check())
    if "--base" in args:
        sys.exit(stamp_base(args[args.index("--base") + 1]))
    version = None
    if "--version" in args:
        version = args[args.index("--version") + 1]
    sys.exit(build(version))
