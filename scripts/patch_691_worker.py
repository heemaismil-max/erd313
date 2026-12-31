#!/usr/bin/env python3
"""Build 691, part two: the worker stops precaching the route chunks up front.

A first visit used to pull every route chunk before the page was usable: 36 files,
about 929 kB, three times the page itself, on the same pipe the lecture is
arriving on. Now the install precaches the shell and the chunks the entry bundle
imports statically - what the first screen actually needs - and the route chunks
are fetched afterwards, once the page has said its first screen is up, and kept
in the same cache so a lecture read once still works offline. Anything opened
before the fill reaches it is stored by the worker's own fetch handler, so
offline does not depend on the fill having finished.

Replay: python3 scripts/patch_691_worker.py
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
    if not DRY:
        open(path, 'w', encoding='utf-8').write(text)
    log.append((name, path, len(new) - len(old)))


# ------------------------------------------------------------------- build_site
sub('scripts/build_site.py',
    'IMPORT_RE = re.compile(r\'(?:from|import)\\s*\\(?\\s*"\\./([A-Za-z0-9._-]+\\.js)"\')',
    'IMPORT_RE = re.compile(r\'(?:from|import)\\s*\\(?\\s*"\\./([A-Za-z0-9._-]+\\.js)"\')\n'
    '# A static import is on the first screen\'s path; import(...) is a route, opened later.\n'
    'STATIC_RE = re.compile(r\'(?:^|[;}])\\s*import\\s*(?:[A-Za-z0-9_${},*\\s]+from\\s*)?"\\./([A-Za-z0-9._-]+\\.js)"\')',
    'static-import regex')

sub('scripts/build_site.py',
    '''def build(version):''',
    '''def static_chunks(entry):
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


def build(version):''',
    'static_chunks')

sub('scripts/build_site.py',
    '''    core = [f"./main.js?v={version}", f"./main.css?v={version}"]
    core += [f"./{name}" for name in sorted(chunks) if name != "main.js"]
    core += DATA + ["./manifest.json"]''',
    '''    eager = set(static_chunks("main.js"))
    core = [f"./main.js?v={version}", f"./main.css?v={version}"]
    core += [f"./{name}" for name in sorted(chunks) if name in eager and name != "main.js"]
    core += DATA + ["./manifest.json"]
    defer = [f"./{name}" for name in sorted(chunks) if name not in eager and name != "main.js"]''',
    'core/defer split')

sub('scripts/build_site.py',
    '''    sw, n = re.subn(r"const CORE = \\[[^\\]]*\\];", core_line.replace("\\\\", "\\\\\\\\"), sw, count=1)
    if n != 1:
        raise SystemExit("sw.js has no CORE list to replace")''',
    '''    sw, n = re.subn(r"const CORE = \\[[^\\]]*\\];", core_line.replace("\\\\", "\\\\\\\\"), sw, count=1)
    if n != 1:
        raise SystemExit("sw.js has no CORE list to replace")
    defer_line = "const DEFER = [" + ",".join(f'"{u}"' for u in defer) + "];"
    sw, n = re.subn(r"const DEFER = \\[[^\\]]*\\];", defer_line.replace("\\\\", "\\\\\\\\"), sw, count=1)
    if n != 1:
        raise SystemExit("sw.js has no DEFER list to replace")''',
    'defer list written')

sub('scripts/build_site.py',
    '''    print(f"v{version}: {len(core)} precached URLs, {len(chunks)} js files in the import graph")''',
    '''    print(f"v{version}: {len(core)} precached URLs, {len(defer)} deferred route chunks, "
          f"{len(chunks)} js files in the import graph")''',
    'build print')

sub('scripts/build_site.py',
    '''    for url in DATA:
        if url[2:] not in listed:
            problems.append(f"{url} is not precached")''',
    '''    for url in DATA:
        if url[2:] not in listed:
            problems.append(f"{url} is not precached")
    deferred = set(re.findall(r'"\\./([^"?]+)"', re.search(r"const DEFER = \\[([^\\]]*)\\]", sw).group(1))) if re.search(r"const DEFER = \\[([^\\]]*)\\]", sw) else set()
    for name in chunks_from("main.js"):
        if name != "main.js" and name not in listed and name not in deferred:
            problems.append(f"{name} is imported but neither precached nor deferred")''',
    'check covers defer')

# ------------------------------------------------------------------------- sw.js
sub('sw.js',
    '''const CORE = [''',
    '''// The routes: fetched after the first screen is up, not before it. Same cache, so a lecture
// read once is offline either way; this list is what fills in while he reads.
const DEFER = [];
const CORE = [''',
    'defer placeholder')

sub('sw.js',
    '''self.addEventListener('message', (e) => {
  if (e.data === 'SKIP_WAITING' || (e.data && e.data.type === 'SKIP_WAITING')) self.skipWaiting();''',
    '''/** The route chunks, one at a time, once the page is up. Never on a metered or slow link. */
let filling = null;
function fillDeferred() {
  if (filling) return filling;
  let conn = null;
  try {
    conn = self.navigator && self.navigator.connection;
  } catch (err) {}
  if (conn && (conn.saveData || /(^|-)2g$/.test(conn.effectiveType || "")))
    return Promise.resolve("skipped");
  filling = (async () => {
    const cache = await caches.open(CACHE);
    for (const url of DEFER) {
      try {
        if (await cache.match(url, { ignoreVary: true })) continue;
        await cache.add(new Request(url, { cache: "reload" }));
      } catch (err) {}
    }
    return "done";
  })();
  return filling;
}

self.addEventListener("message", (e) => {
  if (e.data === 'SKIP_WAITING' || (e.data && e.data.type === 'SKIP_WAITING')) self.skipWaiting();
  // The page's first screen is up: now the rest of the routes can come down.
  if (e.data && e.data.type === 'FILL_DEFERRED') e.waitUntil(fillDeferred());''',
    'fill on message')

sub('sw.js',
    '''    .then(() => self.clients.claim()));''',
    '''    .then(() => self.clients.claim())
    .then(() => new Promise((r) => setTimeout(r, 15000)))
    .then(() => fillDeferred().catch(() => null)));''',
    'fill fallback on activate')

print('patched %d sites' % len(log))
for name, path, delta in log:
    print(f'  {name:26s} {path:22s} {delta:+d} bytes')
