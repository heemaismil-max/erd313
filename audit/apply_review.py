#!/usr/bin/env python3
"""Apply a review file's items to data/explain/<ID>.json.

Reads one review markdown file, parses the item blocks, and applies each one by
replacing a whole `text` value (or a phrase, when the item says scope: phrase).
The whole file is refused if any `exact` string does not match byte-for-byte,
so a partial apply can never happen.

  python3 audit/apply_review.py audit/review-batches/b1/L07.md            # dry run
  python3 audit/apply_review.py audit/review-batches/b1/L07.md --apply
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITEM = re.compile(r'^### (?P<tag>[WK]\d+)\s*·\s*(?P<angle>[^·]+)·\s*(?P<loc>[^·]+)·\s*(?P<cat>[^\n]+)$', re.M)


def parse(path):
    text = open(path, encoding="utf-8").read()
    marks = list(ITEM.finditer(text))
    items = []
    for i, m in enumerate(marks):
        body = text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
        def field(name):
            mm = re.search(rf'^{name}:\s*(?P<v>.*?)(?=\n[a-z]+:|\Z)', body, re.M | re.S)
            return mm.group("v").strip() if mm else None
        exact = field("exact")
        fix = field("fix")
        if exact and exact.startswith("«") and exact.endswith("»"):
            exact = exact[1:-1]
        if fix and fix.startswith("«") and fix.endswith("»"):
            fix = fix[1:-1]
        items.append({
            "tag": m.group("tag"), "angle": m.group("angle").strip(),
            "loc": m.group("loc").strip(), "cat": m.group("cat").strip(),
            "anchor": field("anchor"), "exact": exact, "fix": fix,
            "scope": (field("scope") or "").strip(), "action": (field("action") or "").strip(),
            "problem": field("problem"), "op": field("op"),
        })
    return items


def main(argv):
    path = argv[1]
    apply = "--apply" in argv
    lid = os.path.basename(path).split(".")[0]
    doc_path = os.path.join(ROOT, "data", "explain", f"{lid}.json")
    doc = json.load(open(doc_path, encoding="utf-8"))
    items = parse(path)
    text_items = [i for i in items if i["anchor"] and i["anchor"].endswith(".text") and i["fix"]]
    audio_items = [i for i in items if (i["action"] or "").startswith("re-record")]
    structural = [i for i in items if i["anchor"] and not i["anchor"].endswith(".text")]

    print(f"{lid}: {len(items)} items, {len(text_items)} text, {len(structural)} structural, {len(audio_items)} re-record")

    # validate every text item before touching anything
    plan = []
    for it in text_items:
        m = re.match(r'sections\[(\d+)\]\.turns\[(\d+)\]\.text$', it["anchor"])
        if not m:
            print(f"  SKIP {it['tag']}: anchor not a turn text ({it['anchor']})")
            continue
        s, t = int(m.group(1)), int(m.group(2))
        cur = doc["sections"][s]["turns"][t]["text"]
        if it["scope"] == "phrase":
            if it["exact"] not in cur:
                print(f"  REFUSE {it['tag']}: phrase not found in sections[{s}].turns[{t}]")
                print(f"    exact: {it['exact'][:120]}")
                return 2
            plan.append((it, s, t, cur.replace(it["exact"], it["fix"])))
        else:
            if cur != it["exact"]:
                print(f"  REFUSE {it['tag']}: text does not match byte-for-byte at sections[{s}].turns[{t}]")
                print(f"    file: {cur[:120]}")
                print(f"    exact: {it['exact'][:120]}")
                return 2
            plan.append((it, s, t, it["fix"]))

    for it, s, t, new in plan:
        print(f"  {it['tag']} s{s+1} t{t+1} -> {len(new)} chars")
        if apply:
            doc["sections"][s]["turns"][t]["text"] = new
    if structural:
        print(f"  {len(structural)} structural item(s) need a human: " + ", ".join(i["tag"] for i in structural))
        for i in structural:
            print(f"    {i['tag']}: {i['anchor']} | op: {(i['op'] or '')[:90]}")
    if audio_items:
        print(f"  {len(audio_items)} re-record item(s): " + ", ".join(i["tag"] for i in audio_items))
    if apply and plan:
        json.dump(doc, open(doc_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"  written {doc_path}")
    elif not apply:
        print("  dry run, nothing written")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
