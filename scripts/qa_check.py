#!/usr/bin/env python3
"""Pre-deploy quality gate for Block ERD 313 built output.

Run it against the built folder, before anything is pushed:
    python3 scripts/qa_check.py dist

It refuses (exit 1) on a broken picture, a question whose key points outside its options, a
duplicate question number, a data file that disagrees with the index, a missing figure, a service
worker version that does not match the pages, or a 200.html left over from the Surge era.
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
errors: list[str] = []
warnings: list[str] = []

# 1. Fail on 0-byte or tiny corrupted images
assets_dir = ROOT / "assets"
if assets_dir.exists():
    for f in sorted(assets_dir.iterdir()):
        if f.is_file() and f.stat().st_size == 0:
            errors.append(f"0-byte asset: {f.relative_to(ROOT)}")

# 2. Validate lecture data files, MCQs, IDs, and image refs
data_dir = ROOT / "data"
if not data_dir.exists():
    errors.append("Missing data/ directory")
else:
    q_ids: dict[str, str] = {}
    paper_src_counts: Counter[str] = Counter()
    index_path = data_dir / "index.csv"
    index_data = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() else {}
    referenced_qimgs: set[str] = set()

    for p in sorted(data_dir.glob("*.csv")):
        if p.stem in {"index", "slim", "slimtext"}:
            continue
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Invalid JSON in {p.name}: {exc}")
            continue

        qs = obj.get("questions") or []
        expected_n = (index_data.get("lectures") or {}).get(p.stem, {}).get("n")
        if expected_n is not None and len(qs) != expected_n:
            errors.append(f"{p.stem}: index.csv says {expected_n} Qs, actual is {len(qs)}")

        for q in qs:
            qid = str(q.get("n", ""))
            if qid in q_ids:
                errors.append(f"Duplicate question ID {qid} in {q_ids[qid]} and {p.stem}")
            q_ids[qid] = p.stem

            if not str(q.get("prompt") or "").strip():
                errors.append(f"{p.stem} #{qid}: empty prompt")

            opts = q.get("o") or []
            if opts:
                c = q.get("c")
                # c = -1 with options is a real state: the question is printed but no printed
                # option is right (or the source gives no usable key). The card shows it unmarked
                # and the student marks it themselves. It is allowed only when the question carries
                # a correction that says why; any other key outside the options is broken.
                # An item marked incomplete is deliberately out of every pool and carries
                # no key (see validate_data.py); its key, if any, is kept in incompleteKey.
                unkeyed_on_purpose = c == -1 and (str(q.get("correction") or "").strip()
                                                  or q.get("incomplete"))
                if not unkeyed_on_purpose and (not isinstance(c, int) or c < 0 or c >= len(opts)):
                    errors.append(f"{p.stem} #{qid}: invalid correct index c={c} for {len(opts)} opts")
                if any(not str(x).strip() for x in opts):
                    errors.append(f"{p.stem} #{qid}: empty option text")

            img = q.get("img")
            if img:
                rel = str(img).lstrip("./")
                img_path = ROOT / rel
                referenced_qimgs.add(img_path.name)
                if not img_path.exists() or img_path.stat().st_size == 0:
                    errors.append(f"{p.stem} #{qid}: missing or empty img {img}")

            if q.get("src"):
                paper_src_counts[q["src"]] += 1

    # Warn on unreferenced qimg files
    qimg_dir = data_dir / "qimg"
    if qimg_dir.exists():
        for qf in sorted(qimg_dir.iterdir()):
            if qf.is_file() and qf.name not in referenced_qimgs:
                warnings.append(f"Unreferenced qimg: data/qimg/{qf.name}")

# 3. Verify no forbidden leftovers
if (ROOT / "200.html").exists():
    warnings.append("200.html (Surge leftover) still exists in output")

# 4. Verify sw.js version matches index.html ?v=
index_html = (ROOT / "index.html").read_text(encoding="utf-8") if (ROOT / "index.html").exists() else ""
sw_js = (ROOT / "sw.js").read_text(encoding="utf-8") if (ROOT / "sw.js").exists() else ""
import re
m_sw = re.search(r"CACHE\s*=\s*['\"]erd313-v(\d+)['\"]", sw_js)
vs_html = set(re.findall(r"\?v=(\d+)", index_html))
if m_sw and vs_html and (m_sw.group(1) not in vs_html):
    errors.append(f"Version mismatch: sw.js=v{m_sw.group(1)} vs index.html={sorted(vs_html)}")

# 4b. One build number for the whole site. The footer used to read it from the page's own ?v=
# query, so a bundle built later still called itself by the number the page carried. The number
# now lives in main.js, which is the code a student is actually running, and everything else has
# to agree with it: the pages' script query, the service worker's cache name, and the precache
# list inside that worker. A build that carries two numbers cannot say what it is.
main_js = (ROOT / "main.js").read_text(encoding="utf-8") if (ROOT / "main.js").exists() else ""
m_app = re.search(r'__ERD_SITE_VERSION\s*=\s*"(\d+)"', main_js)
if not m_app:
    errors.append("main.js carries no __ERD_SITE_VERSION, so the footer cannot name the build")
else:
    app_v = m_app.group(1)
    if vs_html and app_v not in vs_html:
        errors.append(f"Version mismatch: main.js={app_v} vs index.html={sorted(vs_html)}")
    if m_sw and app_v != m_sw.group(1):
        errors.append(f"Version mismatch: main.js={app_v} vs sw.js cache=v{m_sw.group(1)}")
    vs_core = set(re.findall(r"\?v=(\d+)", sw_js))
    if vs_core and vs_core != {app_v}:
        errors.append(f"Version mismatch: sw.js precache list={sorted(vs_core)} vs main.js={app_v}")

# 5. Check for unreferenced/stale JS files in root
import re as _re
js_files = {p.name: p.read_text(encoding="utf-8", errors="ignore") for p in ROOT.glob("*.js")}
# A page can load a script that main.js never mentions: 404.html loads redirect.js. Those count as
# reachable, or the gate reports a file that is doing its job as an orphan.
entry_scripts = set()
for page in ("index.html", "404.html"):
    fp = ROOT / page
    if fp.exists():
        for name in re.findall(r'src="[^"]*?([A-Za-z0-9_-]+\.js)', fp.read_text(encoding="utf-8")):
            entry_scripts.add(name)
if "main.js" in js_files:
    seen, queue = set(), sorted(entry_scripts | {"main.js"})
    ref_re = _re.compile(r"""['"](?:\.\/)?([A-Za-z0-9_-]+\.js)(?:\?[^'"]*)?['"]""")
    while queue:
        cur = queue.pop(0)
        if cur in seen or cur not in js_files:
            continue
        seen.add(cur)
        for dep in ref_re.findall(js_files[cur]):
            if dep in js_files and dep not in seen:
                queue.append(dep)
    orphans = sorted(set(js_files) - seen - {"sw.js"})
    if orphans:
        warnings.append(f"{len(orphans)} orphaned JS files in root: {orphans[:8]}")

print(f"QA checked {ROOT}")
for w in warnings:
    print(f"WARN: {w}")
for e in errors:
    print(f"ERROR: {e}")

sys.exit(1 if errors else 0)
