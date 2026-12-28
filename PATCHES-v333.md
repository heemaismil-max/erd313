# What was changed in the built bundle (v333), for porting back into source

The repo holds only built output, so every behaviour change below was made
inside the shipped files. Each entry names the file, the function or region
touched, and why, so the same change can be made in the source tree instead.
New code is written readable; the surrounding minification is untouched.

## main.js
1. `kf(e)` - the question list behind a paper or set route. Was: use the
   questions whose `papers` name it, and only fall back to `src` when none do.
   Now: `(o.papers||[]).some(a=>at(a)===e) || at(o.src||"")===e` - a question
   belongs to a label when the label is one of its papers or its own source.
2. New `__bankCounts()` immediately before `Jp` - returns `index.counts`
   (entries, unique, repeats, mcq, written) so the header never guesses numbers
   before the questions have loaded.
3. `Jp` home header - `fact` now prints "N lectures - TOTAL questions (UNIQUE
   unique)" and `intro` prints "MCQ multiple choice + WRITTEN written", both from
   `__bankCounts()`.
4. `Jp` study-plan table cell (`className:"plan-date"`) - a subject with no date
   of its own renders "Feb 23" plus a `.plan-block` span reading "block MID",
   instead of a bare default date that contradicted the note underneath.

## chunk-KFGQASWJ.js
5. `qt` (exported as `ou`, the question identity key) - also strips a leading
   question number, so "1. What is X" and "What is X" are one question. This is
   what makes the header's unique count equal the validator's.

## chunk-YTOXJXFQ.js
6. `R` (exported as `sa`, the source line under a question) - adds a second
   `.q-repeat` line, "Also appeared in: ...", from `q.appearedIn`, filtered
   against the labels already shown.

## chunk-5W5G2WQC.js
7. `d(e, t)` - replaced. Was: share of the question's words a slide contains.
   Now BM25 over the lecture's `slideTexts`: rare words weigh more, option text
   weighs 0.35 so "which of these is not" works, cover/objectives/reference
   lines are cut by `__slideBody` but the rest of the slide is kept. Returns
   `{slide, text, hit (0-100), terms, why[]}`.
8. `O(e)` (exported as the first match helper, `Ve`) - replaced. Takes the top 2,
   marks them `loose` when the best score is under 12 or fewer than 3 terms
   matched, and returns nothing below 3/100.

## Lecture-ILGSNW5B.js
9. Question card, inside the answered-verdict fragment: the explanation block
   now has an else branch, "No explanation yet." plus a "Suggest an
   explanation" link (wa.me share, same pattern as "Report a wrong answer").
10. Question card, before the options: a `.correction-note` paragraph when the
    question carries `correction`. This is what shows the 2369 conflict before
    the student answers.
11. Explain-more buttons: `aria-label`, the score ("match 13/100"), the
    "Why this slide: a - b - c" line, and an "Open the slide >" hint.

## Exam-LCMEHJE7.js
12. Same three changes as 9-11 (the exam card's explanation block, the
    correction note, and the slide candidates). The exam card's slide entries
    are not buttons - the exam has no slide viewer - so only the why-line and
    score were added there.

## corrections-T3KDJW5A.js
13. Rewritten readable, same export (`CorrectionsPage`) and same props (`go`).
    Adds `Coverage` and `CoverageLine`: they fetch `data/coverage.json` (written
    by scripts/build_index.py) and print entries vs unique, explanations and
    Arabic coverage. The corrections list itself is unchanged.

## main.css
14. Appended only: `.plan-block`, `.explain-why`, `.explain-open`,
    `.why-empty`, `.explain-suggest`, `.cov-line`, `.cov-note`,
    `.correction-note`. No existing rule edited.

## index.html, sw.js
15. `?v=333` on main.css and main.js; `CACHE = 'erd313-v333'`; the `CORE`
    precache list is generated from the import graph by scripts/build_site.py
    (31 JS files plus index.csv, slimtext.csv, coverage.json, manifest.json).

## Not touched
data/explain (another lane owns it), the explained-ids list, and the card
read-aloud voice, which is being fixed in source and must not be duplicated
here.

## Scripts (source-side, safe from a rebuild)
scripts/datamodel.py, build_index.py, validate_data.py, provenance.py,
normalize_written.py, build_site.py. Each has a docstring and a --check mode
where it makes sense.

## Added after the first port note (brief 3)

16. `chunk-M2LNCUF7.js` bank assembly - `if(f.meta)return;` so the four lecture
    notices never enter the question list.
17. `main.js` cram set - `if(D.incomplete)return!1;` so a broken item is never
    drawn into cram (the exam already filtered on its own `se()`).
18. `Lecture-ILGSNW5B.js` and `Exam-LCMEHJE7.js` - new module-scope `__ord(q)`:
    a seeded permutation of option indexes per session (sessionStorage
    `erd313.seed`). The option buttons are drawn in that order, the click still
    records the question's own index, and the verdict letter is looked up
    through the same permutation. Grading logic is untouched.
19. `Exam-LCMEHJE7.js` lecture chips - `aria-label` now starts with the visible
    label ("L24: Lecture 24 <title>"), which is what axe's
    label-content-name-mismatch wants.
20. `chunk-YTOXJXFQ.js` written card - the no-answer note reads "No model answer
    yet."
21. `sw.js` - recordings stream and are never stored on play; `DOWNLOAD_AUDIO`
    stores one with a storage.estimate room check and oldest-first eviction;
    `ranged()` and `evictOldest()` added. Cache name unchanged.
22. `404.html` - absolute paths stamped by `scripts/build_site.py --base`.
