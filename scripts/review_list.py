#!/usr/bin/env python3
"""Build data/review.json: everything in the bank that needs a human to look at it.

Nothing here changes a question. It lists them: prompts that appear more than
once with different correct answers, options like "None of the above", the
lectures where the correct option is most often the longest (a guessing cue),
written questions with no model answer at all, the items marked incomplete, and
the one question deliberately left unkeyed.

    python3 scripts/review_list.py
"""
import json
import statistics
import sys

import datamodel as dm


# Items whose printed options do not belong to the printed prompt. Each one was
# checked against its lecture's slides; none is settled enough to rewrite without
# the paper in front of us, so they are listed rather than guessed.
NEEDS_HUMAN = {
    "L04:2573": "the prompt is a whole page of numbered fill-ins, and the five options (Pancreas, Pituitary, Thyroid, Parathyroid) belong to one of them; the slide does not say which",
    "L15:2631": "the prompt is the fragment 'scalloped margins' and the four options describe thyroid histology; the stem that would connect them is not on the slide",
    "L15:2634": "same fragment as L15:2631 with the options in another order; one of the two is a stray copy",
    "L28:2708": "the prompt is the fragment 'in skeletal muscle and adipose tissues'; slide 3 of the lecture says insulin raises GLUT4 there and 'increases uptake of glucose by accelerating transmembrane transporter', which points at the option about carrying glucose across the membrane, but that option calls insulin itself a transport protein, which the slide does not say",
    "M58:2892": "the prompt is a written paper question (name one sexually transmitted bacterial infection...) and the options are organisms; they do not belong together",
    "P48:2828": "the prompt is a list of four written questions about BPH, and the options are drug classes; they do not belong together",
    "L29:2455": "a real MCQ, but one option reads 'Both a and c' with no b in play, so the printed option set is corrupt; the medical answer is Diabetes mellitus",
    "P02:3029": "the option texts are cut mid-sentence ('It blocks the release of hormones from the'); the lecture says thioamides block iodination and coupling of tyrosines, which points at that option, but the printed text has to be restored first",
}


def main():
    bank = dm.load()
    by_prompt = {}
    for stem, q in dm.questions(bank):
        key = dm.normalize_prompt(q.get("prompt"))
        if key:
            by_prompt.setdefault(key, []).append((stem, q))

    ambiguous = []
    for key, members in by_prompt.items():
        if len(members) < 2:
            continue
        answers = {(q.get("c") if (q.get("o") or []) else None) for _, q in members}
        if len(answers) > 1 and None not in answers:
            ambiguous.append({
                "prompt": members[0][1].get("prompt"),
                "items": [{"id": f"{s}:{q.get('n')}", "answer": (q.get("o") or [])[q["c"]] if isinstance(q.get("c"), int) and 0 <= q.get("c") < len(q.get("o") or []) else ""} for s, q in members],
            })

    none_of_above, worst, no_answer, incomplete, unkeyed = [], [], [], [], []
    per_lecture = {}
    for stem, q in dm.questions(bank):
        options = q.get("o") or []
        if any("none of the above" in (o or "").lower() or "all of the above" in (o or "").lower() or "both a and b" in (o or "").lower() for o in options):
            none_of_above.append(f"{stem}:{q.get('n')}")
        if not options:
            if not q.get("items") and not q.get("details"):
                no_answer.append(f"{stem}:{q.get('n')}")
        elif isinstance(q.get("c"), int) and 0 <= q["c"] < len(options):
            lengths = [len(o) for o in options]
            others = [l for i, l in enumerate(lengths) if i != q["c"]]
            if others and lengths[q["c"]] > max(others):
                row = per_lecture.setdefault(stem, {"n": 0, "longest": 0})
                row["n"] += 1
                row["longest"] += 1
        if q.get("incomplete"):
            incomplete.append(f"{stem}:{q.get('n')}")
        if options and q.get("c") == -1:
            unkeyed.append(f"{stem}:{q.get('n')}")
    for stem, q in dm.questions(bank):
        if (q.get("o") or []) and stem in per_lecture:
            pass
    # denominator: every keyed MCQ per lecture
    counts = {}
    for stem, q in dm.questions(bank):
        if (q.get("o") or []) and isinstance(q.get("c"), int) and q.get("c") >= 0:
            counts[stem] = counts.get(stem, 0) + 1
    for stem, row in per_lecture.items():
        worst.append({"lecture": stem, "keyedMcq": counts.get(stem, 0), "correctIsLongest": row["longest"],
                      "pct": round(100 * row["longest"] / max(1, counts.get(stem, 0)))})
    worst.sort(key=lambda r: -r["pct"])

    out = {
        "generated": "by scripts/review_list.py",
        "ambiguousAnswers": ambiguous[:200],
        "noneOfTheAbove": none_of_above,
        "writtenWithoutAnswer": no_answer,
        "incomplete": incomplete,
        "unkeyed": unkeyed,
        "answerLengthCue": {"worstLectures": worst[:12]},
        "needsHuman": [{"id": k, "why": v} for k, v in NEEDS_HUMAN.items()],
    }
    with open(f"{dm.DATA}/review.json", "w", encoding="utf-8") as fh:
        fh.write(json.dumps(out, ensure_ascii=False))
    print(f"review.json: {len(ambiguous)} prompts with different answers, "
          f"{len(none_of_above)} with a none/all-of-the-above option, "
          f"{len(no_answer)} written with no answer at all, {len(incomplete)} incomplete, "
          f"{len(unkeyed)} unkeyed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
