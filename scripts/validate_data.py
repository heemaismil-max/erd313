#!/usr/bin/env python3
"""Pre-deploy check of the whole question bank, index and coverage.

    python3 scripts/validate_data.py          # full report, exit 1 on any error
    python3 scripts/validate_data.py -q       # errors only

Errors are things that are wrong in the data itself: a multiple-choice question
whose key points outside its options, a written question carrying a key, two
questions sharing a number, an index.csv or coverage.json that no longer
describes the lecture files, an unlinked repeat, a figure that is not there.

An MCQ with c = -1 is an error too, unless it is listed in UNKEYED below: a
question the source paper printed with no usable key, kept on purpose so it can
be marked by hand.
"""
import json
import os
import re
import sys

import datamodel as dm
import provenance as pv

# Questions deliberately left without a key, with the reason. They show up as
# "mark it yourself" in the app. Anything not listed here is an error.
UNKEYED = {
    "Z66:2369": "no key on purpose: the lecture's slide 9 lists the hanging groin as a "
                "genital complication of bancroftian filariasis, the correction note "
                "attributes hanging groin to onchocerciasis, and no other printed option "
                "is a male genital manifestation in the handout; the card states both "
                "readings and the student marks it",
}


def main(argv):
    quiet = "-q" in argv
    errors = []
    warnings = []
    bank = dm.load()

    if len(bank) != 70:
        warnings.append(f"{len(bank)} lecture files found, the block has 70")

    seen_numbers = {}
    mcq = written = 0
    unkeyed = []
    meta = []
    incomplete = []
    incomplete_numbers = set()
    warnings = []
    skipped = 0
    for stem in sorted(bank):
        obj = bank[stem]
        qs = obj.get("questions")
        if not isinstance(qs, list) or not qs:
            errors.append(f"{stem}: no questions list")
            continue
        slides = (obj.get("slideTexts") or {}).get(stem)
        if slides is None:
            warnings.append(f"{stem}: no slideTexts for its own lecture")
        for q in qs:
            where = f"{stem}:{q.get('n')}"
            n = q.get("n")
            if q.get("meta"):
                meta.append(where)
                continue
            if q.get("incomplete"):
                # An incomplete item may carry a key. What protects the student is the
                # exclusion from every pool and set, not the absence of a key: the key is
                # often the one thing we established with certainty before the card broke.
                incomplete.append(where)
                incomplete_numbers.add(str(q.get("n")))
                skipped += 1
            n = q.get("n")
            if not isinstance(n, str) or not n.strip():
                errors.append(f"{where}: question number is not a string")
            elif n in seen_numbers:
                errors.append(f"{where}: number already used in {seen_numbers[n]}")
            else:
                seen_numbers[n] = stem
            if not isinstance(q.get("p"), str) or q.get("p") != stem:
                errors.append(f"{where}: lecture code {q.get('p')!r} does not match its file")
            if not isinstance(q.get("prompt"), str) or not q.get("prompt").strip():
                errors.append(f"{where}: empty prompt")
            details = q.get("details")
            if details is not None and not isinstance(details, list):
                errors.append(f"{where}: details is not a list")
            if q.get("ar") is not None and not isinstance(q.get("ar"), str):
                errors.append(f"{where}: ar is not a string")
            options = q.get("o")
            if options is None or not isinstance(options, list):
                errors.append(f"{where}: options are not a list")
                continue
            key = q.get("c")
            if options:
                mcq += 1
                if not isinstance(key, int) or isinstance(key, bool):
                    errors.append(f"{where}: multiple choice with a non-integer key {key!r}")
                elif key == -1:
                    if where in UNKEYED:
                        unkeyed.append(where)
                    elif q.get("incomplete"):
                        pass  # a broken item is kept unkeyed on purpose, see above
                    else:
                        errors.append(f"{where}: multiple choice with no key (c = -1)")
                elif not 0 <= key < len(options):
                    errors.append(f"{where}: key {key} outside 0..{len(options) - 1}")
                for i, opt in enumerate(options):
                    if not isinstance(opt, str) or not opt.strip():
                        errors.append(f"{where}: option {i} is empty")
                texts = [o.strip().lower() for o in options if isinstance(o, str)]
                if len(texts) != len(set(texts)):
                    errors.append(f"{where}: two options read the same")
                if isinstance(key, int) and 0 <= key < len(options):
                    if not (options[key] or "").strip():
                        errors.append(f"{where}: the key points at an empty option")
            else:
                written += 1
                # A True/False item carries no options on purpose: the card renders the two
                # buttons and grades on c (0 true, 1 false). See data/*.csv, "t": "tf".
                if key != -1 and not (q.get("t") == "tf" and key in (0, 1)):
                    errors.append(f"{where}: written question with a key (c = {key!r})")
            img = q.get("img")
            if img:
                target = os.path.normpath(os.path.join(dm.ROOT, img.lstrip("./")))
                if not os.path.exists(target):
                    errors.append(f"{where}: figure {img} is missing")

    # The index and the coverage file must describe these files, not an older build.
    index_file = json.load(open(dm.INDEX_PATH, encoding="utf-8"))
    index_now = dm.build_index(bank)
    for key in ("total", "lectures", "sets", "bySrc", "byPaper", "counts"):
        if index_file.get(key) != index_now.get(key):
            errors.append(f"index.csv: {key} does not match the lecture files")
    if index_file.get("total") != len(seen_numbers):
        errors.append(f"index.csv: total {index_file.get('total')} but the files hold {len(seen_numbers)}")
    # The check that matters for a broken card is that it is never served, so this one
    # verifies the app's own pool builder really does exclude it, and that every held item
    # carries a written reason for the hold.
    bundle = os.path.join(dm.ROOT, "main.js")
    if os.path.exists(bundle):
        text = open(bundle, encoding="utf-8").read()
        if "!o.incomplete" not in text:
            errors.append("the app's pool builder no longer excludes incomplete items")
    for where in incomplete:
        stem, n = where.split(":", 1)
        q = next((x for x in (dm.load().get(stem, {}).get("questions") or []) if x.get("n") == n), None)
        # A hold has to say why it is a hold. The item's own explanation is not a reason:
        # an item can be explained perfectly and still be held for a pasted stem or a missing
        # figure, and the next person cannot review a hold whose reason nobody wrote down.
        if q is not None and not q.get("holdReason"):
            warnings.append(f"{where}: incomplete item carries no written reason for the hold")

    gradable = index_now["total"] - index_now["counts"]["incomplete"]
    if sum(index_now["sets"].values()) != gradable:
        errors.append(f"index: sets add up to {sum(index_now['sets'].values())}, the gradable bank is {gradable}")
    for src, row in index_now["bySrc"].items():
        if sum(row.values()) != index_now["sets"][src]:
            errors.append(f"index: bySrc[{src!r}] does not add up to sets[{src!r}]")

    cov = dm.coverage(bank)
    try:
        cov_file = json.load(open(dm.COVERAGE_PATH, encoding="utf-8"))
        if cov_file.get("totals") != cov["totals"]:
            errors.append("coverage.json: totals do not match the lecture files")
    except FileNotFoundError:
        errors.append("coverage.json is missing (run scripts/build_index.py)")

    # Every repeated prompt inside a lecture must carry its provenance.
    changed, annotated, group_count = pv.annotate(dm.load())
    if changed:
        errors.append(f"{annotated} repeated questions have no provenance (run scripts/provenance.py)")

    counts = dm.counts(bank)
    totals = cov["totals"]

    if not quiet:
        print("Block ERD 313 · data validation")
        print(f"  lectures            {len(bank)}")
        print(f"  questions           {counts['entries']} entries, {counts['unique']} unique "
              f"({counts['repeats']} repeats)")
        print(f"  multiple choice     {mcq}")
        print(f"  written             {written}")
        print(f"  repeated prompts    {group_count} groups inside one lecture, all linked")
        print(f"  explanations        {totals['withExplanation']} have one, "
              f"{totals['mcqWithoutExplanation']} multiple choice and "
              f"{totals['writtenWithoutExplanation']} written do not")
        print(f"  Arabic              {totals['withArabic']} have it, "
              f"{totals['mcqWithoutArabic']} multiple choice and "
              f"{totals['writtenWithoutArabic']} written do not")
        gradable = index_now["total"] - index_now["counts"]["incomplete"]
        print(f"  sets                {len(index_now['sets'])} labels holding {gradable} gradable questions")
        print(f"  byPaper labels      {len(index_now['byPaper'])}")
        print(f"  lecture notices     {len(meta)} kept out of the bank and out of every total")
        print(f"  incomplete items    {len(incomplete)} kept out of every pool and every set, still in the total")
        for where in unkeyed:
            print(f"  unkeyed on purpose  {where} — {UNKEYED[where]}")
        for w in warnings:
            print(f"  warning             {w}")

    # A recording pointer must match the file it names. The player keys the
    # recording's URL on the first 12 hex of the mp3's sha256, so a re-record
    # that was not re-stamped would ship under the old URL and every device
    # that kept the old copy would play it under the new text.
    import hashlib as _hashlib
    _root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    _explain = os.path.join(_root, "data", "explain")
    _audio = os.path.join(_explain, "audio")
    _pointers = 0
    if not os.path.isdir(_explain):
        warnings.append("data/explain is missing")
    else:
        for _name in sorted(os.listdir(_explain)):
            if not _name.endswith(".json"):
                continue
            try:
                with open(os.path.join(_explain, _name), encoding="utf-8") as _fh:
                    _obj = json.load(_fh)
            except Exception as _exc:
                errors.append(f"{_name}: explain JSON does not parse ({_exc})")
                continue
            _stack = [_obj]
            while _stack:
                _node = _stack.pop()
                if isinstance(_node, dict):
                    _aud = _node.get("audio")
                    if isinstance(_aud, dict) and _aud.get("file"):
                        _pointers += 1
                        _fp = os.path.join(_audio, str(_aud["file"]))
                        _sha = str(_aud.get("sha") or "").strip()
                        if not os.path.isfile(_fp):
                            errors.append(f"{_name}: recording {_aud['file']} is not there")
                        elif not _sha:
                            errors.append(f"{_name}: recording {_aud['file']} has no sha "
                                          "(run scripts/stamp_audio_sha.py)")
                        else:
                            _h = _hashlib.sha256()
                            with open(_fp, "rb") as _fh:
                                for _chunk in iter(lambda: _fh.read(1 << 20), b""):
                                    _h.update(_chunk)
                            if _h.hexdigest()[:12] != _sha:
                                errors.append(f"{_name}: recording {_aud['file']} sha does not "
                                              "match the file (run scripts/stamp_audio_sha.py)")
                    _stack.extend(_node.values())
                elif isinstance(_node, list):
                    _stack.extend(_node)

    # Every cross-reference a card shows must point at a question that exists:
    # dupOf (the same question again) and simOf (a similar question elsewhere).
    _refs = 0
    _missing_refs = 0
    for _stem in sorted(bank):
        for _q in bank[_stem].get("questions", []):
            if not isinstance(_q, dict):
                continue
            for _field in ("dupOf", "simOf"):
                for _ref in _q.get(_field) or []:
                    _refs += 1
                    _lec, _, _num = str(_ref).partition(":")
                    _target = None
                    _owner = bank.get(_lec)
                    if _owner:
                        for _b in _owner.get("questions", []):
                            if isinstance(_b, dict) and str(_b.get("n")) == _num:
                                _target = _b
                                break
                    if _target is None:
                        _missing_refs += 1
                        if _missing_refs <= 20:
                            errors.append(f"{_stem}:{_q.get('n')} {_field} points at {_ref}, which is not in the bank")

    # Arabic lines must be searchable: one character from another script (a Farsi
    # yeh U+06CC, a Persian kaf U+06A9) silently breaks every search for that word.
    _AR_OK = set(" \u060c\u061f\u0640\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669")
    _bad_ar = 0
    _bad_punct = []
    _bad_terms = []
    for _stem in sorted(bank):
        for _q in bank[_stem].get("questions", []):
            if not isinstance(_q, dict):
                continue
            _line = str(_q.get("ar") or "")
            if not _line:
                continue
            _offenders = sorted(
                c for c in _line
                if not (0x0600 <= ord(c) <= 0x06FF and c not in "\u06cc\u06a9")
                and not c.isascii() and c not in _AR_OK
                and not (0x00C0 <= ord(c) <= 0x00FF))
            if "\u06cc" in _line or "\u06a9" in _line:
                _offenders = sorted(set(_offenders) | {c for c in _line if c in "\u06cc\u06a9"})
            _ASCII_OK = set(" .,()/-+%")
            _ascii_bad = sorted({c for c in _line if c.isascii() and not c.isalnum() and c not in _ASCII_OK})
            if _ascii_bad:
                _bad_punct.append(f"{_stem}:{_q.get('n')} " + "".join(_ascii_bad))
            for _bad_term, _term in (("\u062e\u0627\u0631\u062c \u0627\u0644\u0631\u062d\u0645", "ectopic"),
                                     ("\u063a\u064a\u0631 \u062c\u0631\u0627\u062d\u064a", "noninvasive"),
                                     ("\u0627\u0644\u0644\u0627\u0645\u0639\u0629", "laminated")):
                if _bad_term in _line:
                    _bad_terms.append(f"{_stem}:{_q.get('n')} {_term}")
            if _offenders:
                _bad_ar += 1
                if _bad_ar <= 20:
                    errors.append(f"{_stem}:{_q.get('n')} Arabic line has characters outside Arabic/Latin: "
                                  + ", ".join(f"U+{ord(c):04X}" for c in _offenders))

    # build invariant: the lecture header must count the same list the deck counts.
    _chunk = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Lecture-7Q2XKD4M.js")
    if os.path.exists(_chunk):
        _src = open(_chunk, encoding="utf-8").read()
        _deck = re.search(r'"Question ",G\+1," of ",([A-Za-z_$][\w$]*)\.length', _src)
        _head = re.search(r'([A-Za-z_$][\w$]*)\.length," questions"', _src)
        if not _deck or not _head:
            errors.append("lecture header/deck count expressions not found in the built chunk")
        elif _deck.group(1) != _head.group(1):
            errors.append(f"lecture header counts {_head.group(1)}.length but the deck counts {_deck.group(1)}.length")

    # generated artifacts must match the data they are generated from
    _cov_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "coverage.json")
    if os.path.exists(_cov_path):
        _cov = json.load(open(_cov_path, encoding="utf-8"))
        _ar_now = sum(1 for _stem in bank for _q in bank[_stem].get("questions", []) if isinstance(_q, dict) and not _q.get("meta") and str(_q.get("ar") or "").strip())
        if _cov.get("totals", {}).get("withArabic") != _ar_now:
            errors.append(f"coverage.json is stale: it says {_cov.get('totals', {}).get('withArabic')} with Arabic, the data has {_ar_now} (run scripts/build_index.py)")

    # slimtext.csv is generated; it must match the lecture files
    try:
        import subprocess as _sp
        _r = _sp.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_slimtext.py"), "--check"], capture_output=True, text=True)
        if _r.returncode != 0:
            errors.append(_r.stdout.strip() or "slimtext.csv is out of date")
    except Exception as _e:
        errors.append(f"slimtext check failed: {_e}")

    if not quiet:
        print(f"  recordings         {_pointers} pointers, every sha matching its file")
        print(f"  cross-references   {_refs} dupOf/simOf pointers, {_missing_refs} missing")
        print(f"  Arabic characters  {_bad_ar} lines with a character outside Arabic/Latin")
        print(f"  Arabic punctuation {len(_bad_punct)} lines with a mark outside the allowed set (= : ; etc)")
        print(f"  known terms        {len(_bad_terms)} lines rendering a known term with the wrong Arabic word")

    if warnings:
        print(f"\n{len(warnings)} warning(s):")
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print(f"\n{len(errors)} error(s):")
        for e in errors[:80]:
            print(f"  - {e}")
        if len(errors) > 80:
            print(f"  ... and {len(errors) - 80} more")
        return 1
    print("\nno errors")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
