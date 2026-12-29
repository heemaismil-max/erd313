#!/usr/bin/env python3
"""Build L02's data half: explain JSON, slide texts, audio renaming.

Dry run by default; --apply writes. Audio work only happens with --apply.
"""
import json, os, sys, hashlib, subprocess, shutil

ROOT = "/workspace/erd313"
APPLY = "--apply" in sys.argv
NEW = json.load(open(f"{ROOT}/audit/l02-narration-v2.json", encoding="utf-8"))
DECK = json.load(open(f"{ROOT}/audit/l02-ppt-slides.json", encoding="utf-8"))
OLD = json.load(open(f"{ROOT}/data/explain/L02.json", encoding="utf-8"))
old = OLD["sections"]

GRID = {
    1: ("Introduction and learning objectives", [1, 2, 3]),
    2: ("General Principles and Major Characteristics of Endocrine Glands", [4, 5, 6, 7, 8, 9]),
    3: ("Ultrastructure of protein, peptide and steroid-secreting cells", [10, 11, 12]),
    4: ("The Pituitary Gland: Structure and Pars Distalis", [13, 14, 15, 16, 25]),
    5: ("The pars distalis and its cells: chromophobes, chromophils and acidophils", [17, 18, 19, 20, 21]),
    6: ("Basophils, the comparison table and the stained section", [22, 23, 24]),
    7: ("The pars nervosa, hypothalamic-hypophyseal tract, Herring bodies and pituicytes", [26, 27, 28, 29, 30]),
    8: ("Blood supply and the hypophyseal portal system", [31, 32, 33]),
    9: ("The Pineal Gland", [34, 35, 36, 37]),
    10: ("Diffuse Neuroendocrine System (DNES) Cells", [38, 39, 40, 41, 42]),
    11: ("Self-assessment from the handout", [43]),
}
# kept sections: new index -> (old index, turn page map)
KEPT = {
    2: (2, [4, 5, 5, 7, 7, 8, 8, 8, 8, 6, 6, 7, 7]),
    4: (3, [13, 14, 16, 25, 25, 15, 13, 15, 15]),
    5: (4, [17, 18, 19, 21, 21, 20, 20, 21, 21]),
    9: (8, [34, 35, 35, 36, 36, 36, 37]),
    10: (9, [38, 38, 40, 41, 41, 42, 42]),
}
NEW_TEXT = {s["index"]: s for s in NEW["sections"]}
AUDIO_RENAME = {  # old file -> new file, executed in this order
    "L02-s09.mp3": "L02-s10.mp3",
    "L02-s08.mp3": "L02-s09.mp3",
    "L02-s04.mp3": "L02-s05.mp3",
    "L02-s03.mp3": "L02-s04.mp3",
}
AUDIO_RETIRE = ["L02-s10.mp3", "L02-s07.mp3", "L02-s06.mp3", "L02-s05.mp3"]
NEW_TAKES = {1: "L02-s01.mp3", 3: "L02-s03.mp3", 6: "L02-s06.mp3", 7: "L02-s07.mp3", 8: "L02-s08.mp3"}
SECTION_AUDIO = {  # new index -> file after the moves
    1: "L02-s01.mp3", 2: "L02-s02.mp3", 3: "L02-s03.mp3", 4: "L02-s04.mp3", 5: "L02-s05.mp3",
    6: "L02-s06.mp3", 7: "L02-s07.mp3", 8: "L02-s08.mp3", 9: "L02-s09.mp3", 10: "L02-s10.mp3",
}
NOTE_25 = ("السلايد 25 بتكمل أجزاء ال pituitary اللي بدأت في السلايدات 13 إلى 16، "
           "وهي عن ال pars tuberalis وال pars intermedia.")
QA_LABEL = ("الأسئلة دي من صفحة التقييم الذاتي في الملزمة، ومش مشروحة بالصوت زي باقي الأقسام.")


def sha12(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:12]


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path], capture_output=True, text=True)
    return round(float(out.stdout.strip()), 1)


def audio_obj(fname):
    p = f"{ROOT}/data/explain/audio/{fname}"
    if not os.path.exists(p):
        return {"file": fname, "sha": "PENDING", "durationSeconds": 0, "bytes": 0}
    return {"file": fname, "sha": sha12(p), "durationSeconds": duration(p),
            "bytes": os.path.getsize(p)}


def build():
    out = []
    for idx in range(1, 12):
        title, pages = GRID[idx]
        if idx in NEW_TEXT:
            src = NEW_TEXT[idx]
            sec = {"title": title, "pages": pages, "blocks": [],
                   "turns": [{"speaker": t["speaker"], "text": t["text"], "page": t["page"], "lang": "ar"}
                             for t in src["turns"]],
                   "keyPoints": src["keyPoints"], "questions": src["questions"]}
            if idx in SECTION_AUDIO:
                sec["audio"] = audio_obj(SECTION_AUDIO[idx])
            sec["arabicShare"] = src["arabicShare"]
            sec["estSeconds"] = src["estSeconds"]
            for t, s in zip(sec["turns"], src["turns"]):
                t["arabicWords"] = s["arabicWords"]; t["englishWords"] = s["englishWords"]; t["estSeconds"] = s["estSeconds"]
        elif idx in KEPT:
            oi, pmap = KEPT[idx]
            o = old[oi - 1]
            assert len(o["turns"]) == len(pmap), (idx, len(o["turns"]), len(pmap))
            turns = []
            for t, pg in zip(o["turns"], pmap):
                nt = dict(t); nt["page"] = pg; turns.append(nt)
            sec = {"title": title, "pages": pages, "blocks": [], "turns": turns,
                   "keyPoints": o.get("keyPoints", []), "questions": o.get("questions", []),
                   "audio": audio_obj(SECTION_AUDIO[idx])}
            import re as _re
            AR = _re.compile(r"[\u0600-\u06FF]"); LAT = _re.compile(r"[A-Za-z]")
            aw = ew = 0; est = 0.0
            for t in sec["turns"]:
                toks = t["text"].split()
                a = sum(1 for w in toks if AR.search(w)); e = sum(1 for w in toks if LAT.search(w) and not AR.search(w))
                t["arabicWords"] = a; t["englishWords"] = e; t["estSeconds"] = round((a + e) / 2.4, 1)
                aw += a; ew += e; est += t["estSeconds"]
            sec["arabicShare"] = round(aw / (aw + ew), 4); sec["estSeconds"] = round(est, 1)
        else:  # idx == 11, the question block
            o = old[10 - 1]
            sec = {"title": title, "pages": pages,
                   "blocks": [{"type": "explanation", "markdown": QA_LABEL}],
                   "turns": [], "keyPoints": [], "questions": o.get("questions", [])}
        if idx == 4:
            sec["keyPoints"] = [NOTE_25] + [k for k in sec.get("keyPoints", [])]
        out.append(sec)
    return out


def coverage(sections):
    pages = []
    for n in range(1, 44):
        holders = [s["title"] for s in sections if n in s["pages"]]
        assert len(holders) == 1, (n, holders)
        pages.append({"page": n, "status": "explained", "sectionTitles": holders})
    return {"pages": pages}


def main():
    sections = build()
    doc = dict(OLD)
    doc["sections"] = sections
    doc["lecture"] = dict(OLD.get("lecture", {}))
    doc["lecture"]["pages"] = [1, 43]
    doc["coverage"] = coverage(sections)
    # report
    allpages = sorted(p for s in sections for p in s["pages"])
    print("sections:", len(sections), "| pages claimed:", len(allpages), "| unique:", len(set(allpages)))
    assert allpages == list(range(1, 44)), "grid does not cover 1..43 exactly once"
    for i, s in enumerate(sections, 1):
        print(f"  S{i} {len(s['turns'])} turns pages={s['pages']} audio={s.get('audio',{}).get('file','-')} "
              f"share={s.get('arabicShare','-')} kp={len(s.get('keyPoints',[]))} q={len(s.get('questions',[]))}")
    texts = [d["text"] for d in DECK]
    print("deck texts:", len(texts), "| empty:", [i+1 for i, t in enumerate(texts) if not t.strip()])
    csvdoc = json.load(open(f"{ROOT}/data/L02.csv", encoding="utf-8"))
    print("slideTexts before:", len(csvdoc["slideTexts"]["L02"]))
    if APPLY:
        json.dump(doc, open(f"{ROOT}/data/explain/L02.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        csvdoc["slideTexts"]["L02"] = texts
        json.dump(csvdoc, open(f"{ROOT}/data/L02.csv", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        ad = f"{ROOT}/data/explain/audio"
        present = sorted(f for f in os.listdir(ad) if f.startswith("L02-s") and f.endswith(".mp3"))
        expect = [f"L02-s{i:02d}.mp3" for i in range(1, 11)]
        assert present == expect, (present, expect)
        for f in expect:
            o = audio_obj(f)
            assert o["sha"] != "PENDING", f
            print("  ", f, o["sha"], o["bytes"], o["durationSeconds"])
        print("written")
    else:
        print("dry run, nothing written")


main()
