"""Shared model of the Block ERD 313 question bank.

Everything that has to agree about the bank reads it through this module, so
the index, the validator and the coverage report can never drift apart:

  load()          the 70 lecture files, as {lecture id: parsed json}
  build_index()   data/index.csv, derived from the lecture files only
  coverage()      how many questions have an explanation and how many have Arabic
  groups()        repeated prompts, within one lecture and across the bank

A lecture file is JSON in a .csv name: {"questions": [...], "slideTexts": {...}}.

Membership rules for data/index.csv are the ones the app itself uses (the kf()
helper in the bundle): a question belongs to a set or a paper when that label is
in its "papers" list, or when it is the question's own "src". A question can
belong to more than one label, which is how a quiz question that also came back
in a past paper keeps both.
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
# slides.csv is the search index built by scripts/build_slides.py, not a lecture file.
NOT_LECTURES = {"index", "slim", "slimtext", "slides"}
INDEX_PATH = os.path.join(DATA, "index.csv")
COVERAGE_PATH = os.path.join(DATA, "coverage.json")


def lecture_files():
    out = []
    for path in sorted(glob.glob(os.path.join(DATA, "*.csv"))):
        stem = os.path.basename(path)[:-4]
        if stem in NOT_LECTURES:
            continue
        out.append((stem, path))
    return out


def load():
    bank = {}
    for stem, path in lecture_files():
        with open(path, encoding="utf-8") as fh:
            bank[stem] = json.load(fh)
    return bank


def questions(bank, include_meta=False, skip_incomplete=False):
    """Every question in the bank as (lecture id, question).

    Questions flagged "meta" are lecture notices that ended up in the paper
    ("Which material is the required one for lecture 38?"). They stay in the
    file so nothing is lost, but they are not questions: every count and every
    pool leaves them out.
    """
    for stem in bank:
        for q in bank[stem].get("questions") or []:
            if q.get("meta") and not include_meta:
                continue
            if q.get("incomplete") and skip_incomplete:
                continue
            yield stem, q


def normalize_prompt(text):
    """The comparison key for 'the same question'.

    Lowercased, leading numbering dropped, every run of punctuation turned into
    one space. Two prompts that differ only in case, punctuation or the "1." in
    front count as the same question.
    """
    s = (text or "").lower()
    s = re.sub(r"^[\s\W_]*\d+[).:\-]?\s*", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def labels(question):
    """The set labels a question carries: its source, else its papers."""
    src = question.get("src") or ""
    if src:
        return [src]
    return list(question.get("papers") or [])


def _paper_labels(bank):
    out = set()
    for _, q in questions(bank):
        for paper in q.get("papers") or []:
            out.add(paper)
    return out


PAGE_SKIP_LABELS = {"quiz", "Quiz question", "\u0633\u0624\u0627\u0644 \u0643\u0648\u064a\u0632", "formative", "gd", "GD"}


def question_identity(q):
    """The app's own question identity (chunk-4B241852, qt), ported exactly.

    The certificates page counts one question once however many lectures it
    appears in, and it does that by this key. The index must count the same way
    or the two disagree by one on every source that holds a repeat.
    """
    import re as _re
    text = str(q.get("prompt") or "").lower()
    text = _re.sub(r"^[^A-Za-z0-9]*\d+[).:\-]?\s*", "", text)
    text = _re.sub(r"[^a-z0-9]+", " ", text)
    return text.strip()


def build_index(bank):
    """data/index.csv as a dict, computed from the lecture files alone.

    "counts" carries the numbers the header and the coverage page print, so the
    page never has to guess them before the questions have finished loading.

    Two membership rules, because the site asks two different questions and the
    answers are not the same number:

      sets / bySrc  a SET (quiz, formative, GD, written, exam) is the questions whose
                    own source is that set. The /set/ route serves exactly that, with
                    no de-duplication, so this is the count the set screens print.

      byPaper / bySrcIds  a PAPER is every question that was in it: its own source, or
                    any paper in its "papers" list (where else it appeared). One
                    question counts once however many lectures hold a copy, and a
                    held-out question counts nowhere. This is exactly what the app's
                    kf() builds for the paper page, so the home list, the paper page
                    and the certificates page all print one number.

    byPaper and bySrcIds are written together from one pass, and the build fails if
    they ever disagree: they are the same fact in two shapes.
    """
    lectures = {}
    sets = {}
    by_src = {}
    total = 0
    for stem in sorted(bank):
        qs = [q for q in (bank[stem].get("questions") or []) if not q.get("meta") and not q.get("incomplete")]
        slides = bank[stem].get("slideTexts") or {}
        lectures[stem] = {"n": len(qs), "slides": len(slides.get(stem) or [])}
        total += len(qs)
        for q in qs:
            src = q.get("src") or ""
            sets[src] = sets.get(src, 0) + 1
            by_src.setdefault(src, {})
            by_src[src][stem] = by_src[src].get(stem, 0) + 1

    def order(counts):
        return sorted(counts, key=lambda k: (-counts[k], k))

    # A paper holds every question that was in it. The label set is the question's own
    # source plus every paper in its provenance list; a question counts once per label
    # however many lectures hold a copy, and where two copies differ the one that carries
    # a key is the one kept, which is the copy the app's kf() runs.
    kept = {}  # label -> {identity: (lecture, question number, has key)}
    for stem in sorted(bank):
        for q in (bank[stem].get("questions") or []):
            if q.get("meta") or q.get("incomplete"):
                continue
            src = str(q.get("src") or "").strip()
            # The empty label is the site's own practice set: it has no name, and it is the
            # label of every question that came from no paper at all.
            labels = {src}
            for paper in (q.get("papers") or []):
                paper = str(paper or "").strip()
                if paper:
                    labels.add(paper)
            key = question_identity(q)
            has_key = isinstance(q.get("c"), int) and q.get("c") >= 0
            for label in labels:
                slot = kept.setdefault(label, {})
                held = slot.get(key)
                if held is None or (not held[2] and has_key):
                    slot[key] = (stem, int(q.get("n")), has_key)

    by_paper = {}
    by_src_ids = {}
    for label in sorted(kept):
        for stem, number, _has_key in kept[label].values():
            by_paper.setdefault(label, {})
            by_paper[label][stem] = by_paper[label].get(stem, 0) + 1
            if label and label not in PAGE_SKIP_LABELS:
                by_src_ids.setdefault(label, []).append(number)

    # One fact, two shapes: the per-lecture row counts and the list of question numbers
    # behind them. The certificates page reads the list, the home list and the paper page
    # read the rows, and the two must never say different things again.
    for label, ids in by_src_ids.items():
        if not ids:
            raise SystemExit("build_index: bySrcIds wrote an empty list for %r" % (label,))
        if len(set(ids)) != len(ids):
            raise SystemExit("build_index: bySrcIds repeats a question for %r" % (label,))
        rows = sum((by_paper.get(label) or {}).values())
        if rows != len(ids):
            raise SystemExit(
                "build_index: %r has %d questions in byPaper and %d in bySrcIds; "
                "the paper page and the certificates page would print different numbers"
                % (label, rows, len(ids)))

    set_order = order(sets)
    paper_counts = {k: sum(v.values()) for k, v in by_paper.items()}
    paper_order = order(paper_counts)
    numbers = counts(bank)
    mcq = sum(1 for _, q in questions(bank) if q.get("o"))
    unmarkable = sum(1 for _, q in questions(bank) if (q.get("o") or []) and q.get("c", -1) < 0)
    incomplete = sum(1 for _, q in questions(bank) if q.get("incomplete"))
    gradable = numbers["entries"] - incomplete
    return {
        "lectures": {k: lectures[k] for k in sorted(lectures)},
        "sets": {k: sets[k] for k in set_order},
        "bySrc": {k: {lec: by_src[k][lec] for lec in sorted(by_src[k])} for k in set_order},
        "bySrcIds": {k: sorted(by_src_ids[k]) for k in sorted(by_src_ids)},
        "byPaper": {k: {lec: by_paper[k][lec] for lec in sorted(by_paper[k])} for k in paper_order},
        "total": numbers["entries"],
        "counts": {
            "entries": numbers["entries"],
            "unique": numbers["unique"],
            "repeats": numbers["repeats"],
            "mcq": mcq,
            "written": numbers["entries"] - mcq,
            "unmarkable": unmarkable,
            "incomplete": incomplete,
            "gradable": gradable,
        },
    }


def coverage(bank):
    """Explanation and Arabic coverage, per lecture and in all."""
    per_lecture = {}
    totals = {
        "mcq": 0, "written": 0,
        "mcqWithoutExplanation": 0, "writtenWithoutExplanation": 0,
        "mcqWithoutArabic": 0, "writtenWithoutArabic": 0,
        "withExplanation": 0, "withArabic": 0,
    }
    missing_explanation = {}
    missing_arabic = {}
    excluded = {"meta": 0, "incomplete": 0}
    for stem, q in questions(bank, include_meta=True):
        if q.get("meta"):
            excluded["meta"] += 1
        elif q.get("incomplete"):
            excluded["incomplete"] += 1
    for stem in sorted(bank):
        qs = [q for q in (bank[stem].get("questions") or []) if not q.get("meta")]
        row = {"n": len(qs), "mcq": 0, "written": 0, "noExplanation": 0, "noArabic": 0}
        for q in qs:
            mcq = bool(q.get("o"))
            has_exp = bool(q.get("details"))
            has_ar = bool((q.get("ar") or "").strip())
            row["mcq" if mcq else "written"] += 1
            totals["mcq" if mcq else "written"] += 1
            if has_exp:
                totals["withExplanation"] += 1
            else:
                row["noExplanation"] += 1
                missing_explanation.setdefault(stem, []).append(str(q.get("n")))
                totals["mcqWithoutExplanation" if mcq else "writtenWithoutExplanation"] += 1
            if has_ar:
                totals["withArabic"] += 1
            else:
                row["noArabic"] += 1
                missing_arabic.setdefault(stem, []).append(str(q.get("n")))
                totals["mcqWithoutArabic" if mcq else "writtenWithoutArabic"] += 1
        per_lecture[stem] = row
    return {"totals": totals, "excluded": excluded, "perLecture": per_lecture,
            "missingExplanation": missing_explanation, "missingArabic": missing_arabic}


def groups(bank, within_lecture_only=False):
    """Repeated prompts: {(scope, key): [(lecture, question), ...]} for groups > 1."""
    found = {}
    for stem, q in questions(bank):
        key = normalize_prompt(q.get("prompt"))
        if not key:
            continue
        scope = stem if within_lecture_only else "*"
        found.setdefault((scope, key), []).append((stem, q))
    return {k: v for k, v in found.items() if len(v) > 1}


def counts(bank):
    total = 0
    unique = set()
    for _, q in questions(bank):
        total += 1
        key = normalize_prompt(q.get("prompt"))
        if key:
            unique.add(key)
    # The home headline reads these four straight off coverage.json, so they are computed here,
    # from the same bank, rather than stored as numbers in the bundle: a build-time figure drifts
    # with every data-only deploy, and a wrong figure in the largest type is worse than none.
    mcq = sum(1 for _, q in questions(bank) if q.get("o"))
    held = sum(1 for _, q in questions(bank) if q.get("incomplete"))
    return {"entries": total, "unique": len(unique), "repeats": total - len(unique),
            "mcq": mcq, "written": total - mcq, "incomplete": held, "gradable": total - held}
