#!/usr/bin/env python3
"""Find files the site can no longer reach, and say so before deleting anything.

What counts as reachable:
  * every JS file in main.js's import graph, and every "./assets/..." path named
    in those files, in main.css, or in index.html;
  * every question figure named by a lecture file's "img";
  * every recording named by a section of data/explain/<LECTURE>.json.

Anything else in the root, in assets/ or in data/explain/audio is reported as
unreachable with its size. Deletion only happens with --delete, and only for
those three sets - never for data, never for a file this script cannot classify.

    python3 scripts/audit_assets.py            # report only
    python3 scripts/audit_assets.py --delete   # remove what it proved unreachable
"""
import glob
import json
import os
import re
import subprocess
import sys

import build_site
import datamodel as dm

ROOT = dm.ROOT


def referenced_js():
    return set(build_site.chunks_from("main.js"))


def referenced_assets(js_files):
    found = set()
    for name in js_files:
        with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
            found |= set(re.findall(r'"\./(assets/[^"]+)"', fh.read()))
    for name in ("main.css", "index.html", "404.html"):
        path = os.path.join(ROOT, name)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            found |= set(re.findall(r'(?:\./)?(assets/[^"\')\s]+)', text))
    return found


def referenced_figures():
    found = set()
    for _, q in dm.questions(dm.load(), include_meta=True):
        img = q.get("img")
        if img:
            found.add(os.path.normpath(img.lstrip("./")))
    return found


def referenced_audio():
    found = set()
    for path in glob.glob(os.path.join(dm.DATA, "explain", "*.json")):
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        for section in data.get("sections") or []:
            audio = section.get("audio") or {}
            if audio.get("file"):
                found.add(audio["file"])
    return found


def size(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def main(argv):
    delete = "--delete" in argv
    js = referenced_js()
    assets = referenced_assets(js)
    figures = referenced_figures()
    audio = referenced_audio()

    # Entry points are not chunks: sw.js is loaded by the browser, redirect.js by
    # 404.html. Neither is in main.js's import graph, and deleting either takes the
    # site down, so they are never candidates.
    entry_points = {"sw.js", "redirect.js"}
    for name in ("index.html", "404.html"):
        path = os.path.join(ROOT, name)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                entry_points |= {m.split("/")[-1] for m in re.findall(r'(?:src|href)="\.?/?([^"]+\.js)"', fh.read())}
    root_js = {f for f in os.listdir(ROOT) if f.endswith(".js")} - entry_points
    stale_js = sorted(root_js - js)
    present_assets = {f"assets/{f}" for f in os.listdir(os.path.join(ROOT, "assets"))}
    stale_assets = sorted(present_assets - assets)
    audio_dir = os.path.join(dm.DATA, "explain", "audio")
    if os.path.isdir(audio_dir):
        present_audio = {f for f in os.listdir(audio_dir)}
    else:
        # The recordings are not checked out in this working copy; ask git for the names.
        listing = subprocess.run(["git", "ls-tree", "-r", "--name-only", "HEAD", "data/explain/audio"],
                                 cwd=ROOT, capture_output=True, text=True, check=True).stdout
        present_audio = {os.path.basename(line) for line in listing.splitlines() if line.strip()}
    stale_audio = sorted(present_audio - audio)

    # A figure under data/qimg is reachable through a question's img field.
    qimg_dir = os.path.join(dm.DATA, "qimg")
    present_qimg = {f"data/qimg/{f}" for f in os.listdir(qimg_dir)}
    stale_qimg = sorted(present_qimg - figures)

    def total(paths):
        return sum(size(os.path.join(ROOT, p)) for p in paths)

    def audio_size(name):
        path = os.path.join(audio_dir, name)
        if os.path.exists(path):
            return os.path.getsize(path)
        try:
            out = subprocess.run(["git", "cat-file", "-s", f"HEAD:data/explain/audio/{name}"],
                                 cwd=ROOT, capture_output=True, text=True, timeout=20)
            return int(out.stdout.strip() or 0)
        except Exception:
            return 0

    print(f"reachable: {len(js)} js, {len(assets)} assets, {len(figures)} figures, {len(audio)} recordings")
    for label, group in (("root js", stale_js), ("assets", stale_assets),
                         ("audio", stale_audio), ("qimg", stale_qimg)):
        if group:
            if label == "audio":
                mega = sum(audio_size(n) for n in group) / 1048576
            else:
                mega = total(group) / 1048576
            print(f"\nunreachable {label}: {len(group)} files, {mega:.1f} MB")
            for path in group[:8]:
                print(f"  {path}  {audio_size(path) if label == 'audio' else size(os.path.join(ROOT, path))}")
            if len(group) > 8:
                print(f"  ... and {len(group) - 8} more")

    if not delete:
        print("\nreport only; pass --delete to remove the three sets above")
        return 0

    removed = 0
    for group in (stale_js, stale_assets):
        for path in group:
            os.remove(os.path.join(ROOT, path))
            removed += 1
    for name in stale_audio:
        subprocess.run(["git", "rm", "-q", "--ignore-unmatch", f"data/explain/audio/{name}"], cwd=ROOT, check=False)
        removed += 1
    print(f"\ndeleted {removed} files")
    if stale_qimg:
        print(f"left {len(stale_qimg)} unreferenced question figures in place: they are data, not build output")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
